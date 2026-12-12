"""Contract tests for the standalone studio."""
import io
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from zipfile import ZipFile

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
        for part in generate.PARTS:
            name = part + ".stl"
            mesh = self.post("/api/download", {"format":name})
            self.assertEqual(mesh, urlopen(self.base+"/models/default/"+name).read())

    def test_invalid_requests(self):
        for profile in [{"x":1}, {"width":"160"}, {"battery":[]}, {"foot_h":float("inf")}]:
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
        self.assertEqual([len(p["objects"]) for p in plan["plates"]], [2,5])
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
