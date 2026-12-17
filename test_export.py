"""Read STL and 3MF independently and compare the exported geometry."""
import json
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import trimesh

import generate

FOLDER = Path(sys.argv.pop(1)) if __name__ == "__main__" and len(sys.argv)>1 else generate.HERE / "export"


class ExportTest(unittest.TestCase):
    def test_profile(self):
        params = json.loads((FOLDER / "profile.json").read_text())
        self.assertEqual(params.keys(), generate.DEFAULTS.keys())
        self.assertEqual(generate.configure(params)[0], params)
        self.assertEqual(generate.configure(params | {"insert_t": 1.65})[0], params)
        with self.assertRaises(ValueError):
            generate.configure({"screw": 2})
        with self.assertRaises(ValueError):
            generate.configure({"mounts": [[1, 2]]})

    def test_tpu_foot(self):
        p = json.loads((FOLDER / "profile.json").read_text())
        foot = trimesh.load_mesh(FOLDER / "foot.stl")
        self.assertTrue(foot.is_volume)
        self.assertEqual(len(foot.split(only_watertight=False)), 1)
        np.testing.assert_allclose(foot.extents, [
            p["foot_d"], p["foot_d"], p["foot_h"]+p["foot_seat"]-p["foot_tape"]
        ], atol=1e-4)
        self.assertAlmostEqual(foot.bounds[0, 2], 0)

    def test_rear_ports(self):
        p = json.loads((FOLDER / "profile.json").read_text())
        shell = trimesh.load_mesh(FOLDER / "top.stl")
        # In print orientation the rear wall spans Y=0 to Y=wall.
        for depth in (p["wall"] * 0.1, p["wall"] * 0.9):
            segments = trimesh.intersections.mesh_plane(shell, [0, 1, 0], [0, depth, 0])
            xz = segments[:, :, [0, 2]]
            for port in ("audio", "midi", "usb", "power", "led"):
                with self.subTest(port=port, depth=depth):
                    x, z, width, height, _ = p[port]
                    center = np.array([x, p["height"]-z])
                    half_size = np.array([width, height]) / 2 + p["gap"]
                    inside = np.all(abs(xz-center) <= half_size+0.001, axis=(1, 2))
                    contour = xz[inside].reshape(-1, 2)
                    self.assertGreater(len(contour), 0)
                    np.testing.assert_allclose(contour.min(axis=0), center-half_size, atol=1e-4)
                    np.testing.assert_allclose(contour.max(axis=0), center+half_size, atol=1e-4)

    def test_geometry(self):
        p = json.loads((FOLDER / "profile.json").read_text())
        expected = {
            "top": (p["width"], p["depth"], p["height"]-p["seam"]),
            "base": (p["width"], p["depth"], p["pcb_z"]),
        }
        with zipfile.ZipFile(FOLDER / "FM1.3mf") as archive:
            self.assertIsNone(archive.testzip())
            model = ET.fromstring(archive.read("3D/3dmodel.model"))
        self.assertEqual(model.attrib["unit"], "millimeter")
        resources = {o.attrib["id"]: o for o in model.findall("{*}resources/{*}object")}
        items = model.findall("{*}build/{*}item")
        self.assertEqual(len(items), 2)
        seen, bounds = [], []
        for item in items:
            obj = resources[item.attrib["objectid"]]
            name = obj.attrib["name"]
            stl = trimesh.load_mesh(FOLDER / (name+".stl"))
            vertices = [[float(v.attrib[k]) for k in ("x","y","z")]
                        for v in obj.findall(".//{*}vertex")]
            faces = [[int(t.attrib[k]) for k in ("v1","v2","v3")]
                     for t in obj.findall(".//{*}triangle")]
            mesh = trimesh.Trimesh(vertices, faces, process=False)
            for m in [mesh, stl]:
                self.assertTrue(m.is_volume and m.is_watertight and m.is_winding_consistent)
                self.assertEqual(len(m.split(only_watertight=False)), 1)
                np.testing.assert_allclose(m.extents, expected[name], atol=1e-4)
            np.testing.assert_allclose(mesh.triangles, stl.triangles, atol=1e-5)
            transform = np.fromstring(item.attrib["transform"], sep=" ").reshape(4,3)
            mesh.apply_transform(np.column_stack((transform, [0,0,0,1])).T)
            self.assertAlmostEqual(mesh.bounds[0,2], 0, places=5)
            for other in bounds:
                self.assertGreaterEqual(max(mesh.bounds[0,:2]-other[1,:2]), 6.99)
            bounds.append(mesh.bounds)
            seen.append(name)
        self.assertCountEqual(seen, ["top","base"])


if __name__ == "__main__":
    unittest.main()
