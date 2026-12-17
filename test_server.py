"""Contract tests for the standalone studio."""
import base64
import zlib
import io
import json
from pathlib import Path
import struct
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from zipfile import ZipFile

import fullspectrum
import generate
import projects
import server


class StudioTest(unittest.TestCase):
    def setUp(self):
        cache = tempfile.TemporaryDirectory()
        self.addCleanup(cache.cleanup)
        http = server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        http.studio = server.Studio(Path(cache.name))
        self.base = f"http://127.0.0.1:{http.server_port}"
        self.addCleanup(http.server_close)
        self.addCleanup(http.shutdown)
        threading.Thread(target=http.serve_forever, daemon=True).start()

    def post(self, url, payload, origin=None):
        headers = {"Content-Type": "application/json", "Origin": origin or self.base}
        with urlopen(Request(self.base+url, json.dumps(payload).encode(), headers), timeout=10) as result:
            return result.read()

    def test_preview_and_download(self):
        config = json.load(urlopen(self.base+"/api/config"))
        self.assertEqual(config["defaults"], generate.DEFAULTS)
        self.assertEqual(json.loads(self.post("/api/model", {})), {"key":"default"})
        data = self.post("/api/download", {"format":"zip"})
        with ZipFile(io.BytesIO(data)) as archive:
            self.assertTrue(set(server.EXPORTS) <= set(archive.namelist()))
            self.assertEqual(json.loads(archive.read("profile.json")), generate.DEFAULTS)
            self.assertIn(b"FIT TEMPLATE", archive.read("FM1.svg"))
            self.assertEqual(archive.read("web/mark.svg"), urlopen(self.base+"/web/mark.svg").read())
            self.assertIn(b"module base()", archive.read("fm1.scad"))
        for part in generate.STL_PARTS:
            name = part + ".stl"
            mesh = self.post("/api/download", {"format":name})
            self.assertEqual(mesh, urlopen(self.base+"/models/default/"+name).read())

    def test_fullspectrum_artwork(self):
        pixels = bytes(range(256))*256
        art = dict(width=128, height=128, rgba=base64.b64encode(pixels).decode())
        body = dict(format="artwork", artwork=art, wrap=False)
        with ZipFile(io.BytesIO(self.post("/api/download", body))) as archive:
            self.assertEqual(set(archive.namelist()), {"top.obj","top.mtl","top.png"})
            self.assertIn(b"map_Kd top.png", archive.read("top.mtl"))
            png = archive.read("top.png")
            self.assertEqual(zlib.decompress(png[41:-16]), (b"\0"+pixels[:512])*128)
            lines = archive.read("top.obj").decode().splitlines()
        points, faces = generate.load_stl(generate.HERE/"export/top.stl")
        vertices = [line.split()[1:] for line in lines if line.startswith("v ")]
        uv = [line.split()[1:] for line in lines if line.startswith("vt ")]
        triangles = [line.split()[1:] for line in lines if line.startswith("f ")]
        self.assertEqual(len(vertices),len(points))
        self.assertEqual(len(triangles),len(faces))
        flat = 0
        for indices, face in zip(triangles, faces):
            outer = all(abs(points[i][2]) < .0001 for i in face)
            flat += outer
            for j, (pair, i) in enumerate(zip(indices, face)):
                vertex, tex = map(int, pair.split("/"))
                self.assertEqual(vertex, i+1)
                self.assertEqual(tex, i+1 if outer else len(points)+1+j)
                if outer:
                    x,y,_ = points[i]
                    u,v = map(float, uv[tex-1])
                    self.assertAlmostEqual(u, .5+.9*x/generate.DEFAULTS["width"])
                    self.assertAlmostEqual(v, .95-.9*y/generate.DEFAULTS["depth"])
        self.assertTrue(0 < flat < len(faces))
        for bad in (None, art|{"width":1537}, art|{"rgba":"oops"}, art|{"rgba":"!"}):
            with self.assertRaises(HTTPError) as error:
                self.post("/api/download", body|{"artwork":bad})
            self.assertEqual(error.exception.code,400)

    def test_wrapped_artwork(self):
        image = {"width":1, "height":1, "rgba":"AAAA/w=="}
        for part in ("top","base"):
            data = self.post("/api/download",dict(format="artwork",part=part,artwork=image))
            with ZipFile(io.BytesIO(data)) as archive:
                self.assertEqual(set(archive.namelist()),{part+ext for ext in (".obj",".png",".mtl")})
                lines = archive.read(part+".obj").decode().splitlines()
            coords = [tuple(map(float,line.split()[1:])) for line in lines if line.startswith("vt ")]
            faces = [line.split()[1:] for line in lines if line.startswith("f ")]
            points, triangles = generate.load_stl(generate.HERE/f"export/{part}.stl")
            preview = urlopen(self.base+"/models/default/"+part+".uv").read()
            flat, wrapped = preview[:len(preview)//2], preview[len(preview)//2:]
            self.assertEqual(len(wrapped),len(triangles)*24)
            sides = set()
            for j,(face,tri) in enumerate(zip(faces,triangles,strict=True)):
                indexes = [int(pair.split("/")[1])-1 for pair in face]
                if indexes[0]>=len(points):
                    continue
                for k,idx in enumerate(indexes):
                    u,v = struct.unpack_from("<ff",wrapped,24*j+8*k)
                    self.assertAlmostEqual(u,coords[idx][0],places=5)
                    self.assertAlmostEqual(v,coords[idx][1],places=5)
                for axis,limit in ((0,-80.75),(0,80.75),(1,0),(1,96.5)):
                    if all(abs(points[i][axis]-limit)<.001 for i in tri):
                        sides.add((axis,limit))
                        self.assertAlmostEqual(struct.unpack_from("<f",flat,24*j)[0],.02)
                        values = [coords[i][axis] for i in tri]
                        self.assertGreater(max(values)-min(values),1e-7)
                if part=="base":
                    self.assertLessEqual(max(points[i][2] for i in tri),generate.DEFAULTS["seam"]+.001)
            self.assertEqual(len(sides),4)
        for kwargs in ({"part":"ports"},{"wrap":"no"}):
            with self.assertRaises(HTTPError) as error:
                self.post("/api/download",dict(format="artwork",artwork=image,**kwargs))
            self.assertEqual(error.exception.code,400)

    def test_native_image_request(self):
        image = {"width":1, "height":1, "rgba":"AAAA/w=="}
        colors = ["#ffffff", "#000000"]
        body = dict(format="fullspectrum", material="PLA", colors=colors, artwork=image)
        with patch.object(fullspectrum,"available",return_value=False):
            with self.assertRaises(HTTPError) as error:
                self.post("/api/download",body)
            self.assertEqual(error.exception.code,400)
        with patch.object(fullspectrum,"available",return_value=True):
            for bad in (None, ["#123456"], ["#ffffff", "red"]):
                with self.assertRaises(HTTPError) as error:
                    self.post("/api/download",body|{"colors":bad})
                self.assertEqual(error.exception.code,400)
            with patch.object(fullspectrum,"project",return_value=("top.3mf",b"project")) as export:
                self.assertEqual(self.post("/api/download",body),b"project")
                export.assert_called_once_with(generate.HERE/"export","PLA",colors,1,1,bytes([0,0,0,255]),"top",True)

    @unittest.skipUnless(fullspectrum.available(), "Requires the Docker FullSpectrum CLI")
    def test_native_image_roundtrip(self):
        pixels = bytes.fromhex("ff0000ff00ff00ff0000ffffffffffff")
        for material, colors in (("PLA",["#ffffff","#000000"]),
                                 ("PETG",["#ffffff","#00ffff","#ff00ff","#ffff00"])):
            part = "top" if material=="PLA" else "base"
            _, data = fullspectrum.project(generate.HERE/"export",material,colors,2,2,pixels,part)
            with ZipFile(io.BytesIO(data)) as archive:
                image = json.loads(archive.read(fullspectrum.MAP))
                self.assertEqual(archive.read(image["texture_assets"][0]["path"][1:]),pixels)
                zone, = image["volumes"][0]["zones"]
                self.assertTrue(zone["enabled"])
                self.assertEqual([p["fallback_runtime_filament_id"] for p in zone["palette"]],
                                 list(range(1,len(colors)+1)))

    def test_invalid_requests(self):
        for profile in [{"x":1}, {"width":"160"}, {"battery":[]}, {"foot_seat":float("inf")}]:
            with self.assertRaises(HTTPError) as error:
                self.post("/api/model", {"profile":profile})
            self.assertEqual(error.exception.code, 400)
        for payload in [{"format":"../server.py"}, {"format":"zip","printer":"other"}]:
            with self.assertRaises(HTTPError) as error:
                self.post("/api/download",payload)
            self.assertEqual(error.exception.code,400)
        with self.assertRaises(HTTPError) as error:
            self.post("/api/model", {}, "https://example.com")
        self.assertEqual(error.exception.code,403)

    def test_checked_cache(self):
        with patch.object(generate,"generate") as render:
            body = {"profile":{"width":163}}
            first = self.post("/api/model",body)
            self.assertEqual(first,self.post("/api/model",body))
            self.assertEqual(render.call_count,1)
            self.assertEqual(first,self.post("/api/model",body|{"check":True}))
            self.assertEqual(first,self.post("/api/model",body|{"check":True}))
            self.assertEqual(render.call_count,2)

    def test_native_layout_and_presets(self):
        plan = projects.layout(generate.HERE/"export",250,False)
        self.assertEqual([len(p["objects"]) for p in plan["plates"]], [2])
        self.assertTrue(all(not p["plate_name"] for p in plan["plates"]))
        for plate in plan["plates"]:
            for item in plate["objects"]:
                points, _ = generate.load_stl(Path(item["path"]))
                for axis, key in enumerate(("pos_x", "pos_y")):
                    coord = [p[axis]+item[key][0] for p in points]
                    self.assertGreaterEqual(min(coord), 11.99)
                    self.assertLessEqual(max(coord), 238.01)
        with self.assertRaises(ValueError):
            projects.layout(generate.HERE/"export",150,True)
        for target in projects.options():
            for stock in projects.MATERIALS:
                _, _, _, values = projects.profiles(target["id"],stock)
                self.assertEqual(values["filament"]["filament_type"], [stock])


if __name__ == "__main__":
    unittest.main()
