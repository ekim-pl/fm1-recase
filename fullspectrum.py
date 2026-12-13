"""Snapmaker Orca FullSpectrum 0.9.14 native image-map projects."""
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

import projects
import surface

ROOT = "Metadata/fullspectrum/"
MAP = ROOT+"image-maps.json"


def available():
    return os.access(projects.FULL.executable, os.X_OK) and projects.FULL.root.is_dir()


def bindings(mesh, texture, profile, part, wrap):
    vertices = [tuple(float(v.get(k)) for k in "xyz") for v in mesh.findall(".//{*}vertex")]
    faces = [tuple(int(t.get(k)) for k in ("v1","v2","v3")) for t in mesh.findall(".//{*}triangle")]
    # Match ImageMap/VolumeData.cpp on Linux amd64, using the slicer's index order.
    topology = bytearray(struct.pack("<QQ", len(vertices), len(faces)))
    coords, mapped = surface.layout(vertices, faces, profile, part, wrap)
    triangles = []
    for index, face in enumerate(faces):
        topology.extend(struct.pack("<III", *face))
        if not mapped[index]:
            continue
        uv = [value for i in face for value in coords[i]]
        source = dict(kind="texture", texture_asset_ref=texture, wrap_u="clamp", wrap_v="clamp",
                      uvs=uv, corner_rgba=[1.0]*12)
        triangles.append(dict(triangle_index=index, zone_index=0, source=source))
    if not triangles:
        raise ValueError("No exterior panel found.")
    fingerprint = 1469598103934665603
    for byte in topology:
        fingerprint = ((fingerprint ^ byte)*1099511628211) & 0xffffffffffffffff
    return fingerprint, triangles


def embed(path, output, width, height, pixels, profile, part, wrap):
    digest = hashlib.sha256(f"{width}x{height}|".encode()+pixels).hexdigest()
    asset = dict(id="tex-"+digest[:24], display_name="FM-1 artwork", width=width, height=height,
                 path="/"+ROOT+"assets/"+digest+".rgba8")
    with ZipFile(path) as archive:
        files = {name:archive.read(name) for name in archive.namelist()}
    identity = json.loads(files[ROOT+"identity-map.json"])
    volume, = identity["volume_bindings"]
    model, = [name for name in files if name.startswith("3D/Objects/") and name.endswith(".model")]
    fingerprint, faces = bindings(ET.fromstring(files[model]), asset["id"], profile, part, wrap)
    palette = []
    for item in json.loads(files[ROOT+"materials.json"])["physical_filaments"]:
        rgba = [v/255 for v in bytes.fromhex(item["color"][1:])] + [1.]
        palette.append(dict(material_ref=item["id"], target_rgba=rgba,
                            fallback_runtime_filament_id=item["source_index"]))
    zone = dict(id="fm1-panel", display_name="Upper shell" if part=="top" else "Recessed base", enabled=True, render_mode="normal_mix",
                target_sample_size_mm=.4, max_facet_samples=200000, palette=palette)
    mapped = dict(stable_volume_id=volume["stable_volume_id"], topology_fingerprint=fingerprint,
                  zones=[zone], triangle_bindings=faces)
    image = dict(kind="org.fullspectrum.image-maps", schema_version="1.0.0",
                 texture_assets=[asset], volumes=[mapped])
    manifest = json.loads(files[ROOT+"manifest.json"])
    manifest["features"]["required"].append("fs.image-maps.v1")
    manifest["authoritative_sources"]["image_maps"] = "/"+MAP
    manifest["legacy_projection"]["derived_from"].append("/"+MAP)
    rels = files["_rels/.rels"].decode()
    for role, name, mime, content in (
            ("image-maps", "/"+MAP, "image-maps+json", json.dumps(image).encode()),
            ("image-map-asset", asset["path"], "rgba8", pixels)):
        files[name[1:]] = content
        checksum = dict(algorithm="sha256", value=hashlib.sha256(content).hexdigest())
        manifest["parts"].append(dict(path=name, role=role, required=True, checksum=checksum,
                                      content_type="application/vnd.fullspectrum."+mime))
        for suffix, uri in [("", "https://schemas.fullspectrum.dev/3mf/2026/relationships/fs-"+role),
                            ("-keep", "http://schemas.openxmlformats.org/package/2006/relationships/mustpreserve")]:
            rel = f'<Relationship Target="{name}" Id="fm1-{role}{suffix}" Type="{uri}"/>'
            rels = rels.replace("</Relationships>",rel+"</Relationships>")
    files["_rels/.rels"] = rels.encode()
    files[ROOT+"manifest.json"] = json.dumps(manifest).encode()
    with ZipFile(output,"w",ZIP_DEFLATED) as archive:
        for name, data in files.items():
            archive.writestr(name,data)
    return mapped, asset


def project(folder, material, colors, width, height, pixels, part="top", wrap=True):
    profile = json.loads((folder/"profile.json").read_text())
    if (not isinstance(colors,list) or len(colors) not in (2,4)
            or any(not isinstance(c,str) or not re.fullmatch("#[0-9a-fA-F]{6}",c) for c in colors)):
        raise ValueError("Choose two or four filament colors.")
    colors = [c.upper() for c in colors]
    backend, machine, bed, data = projects.profiles("full-u1", material)
    with TemporaryDirectory(prefix="fm1-full-") as directory:
        work = Path(directory)

        def run(*args):
            result = subprocess.run([backend.executable,"--datadir",str(work/"config"),*args],
                                    cwd=work, capture_output=True, timeout=150, text=True, errors="replace")
            log = result.stdout+result.stderr
            if result.returncode:
                print(log[-1800:], flush=True)
                raise ValueError(f"FullSpectrum failed (exit {result.returncode}).")
            return log

        for key in ("machine","process"):
            (work/f"{key}.json").write_text(json.dumps(data[key]))
        filaments = []
        for i,color in enumerate(colors):
            preset = work/f"filament-{i}.json"
            preset.write_text(json.dumps(data["filament"] | {"filament_colour":[color]}))
            filaments.append(str(preset))
        base, draft, final = work/"base.3mf", work/"mapped.3mf", work/f"FM1-FullSpectrum-U1-{part}.3mf"
        run("--load-settings",f"{work}/machine.json;{work}/process.json","--load-filaments",
            ";".join(filaments),"--export-3mf",str(base),str(folder.resolve()/f"{part}.stl"))
        mapped, asset = embed(base,draft,width,height,pixels,profile,part,wrap)
        run("--allow-newer-file","--export-3mf",str(final),str(draft))
        with ZipFile(final) as archive:
            if MAP not in archive.namelist():
                raise ValueError("FullSpectrum did not retain the image map.")
            image = json.loads(archive.read(MAP))
            volume, = image["volumes"]
            settings = json.loads(archive.read("Metadata/project_settings.config"))
            model = ET.fromstring(archive.read("Metadata/model_settings.config"))
            mesh_name, = [name for name in archive.namelist() if name.startswith("3D/Objects/") and name.endswith(".model")]
            fingerprint, expected = bindings(ET.fromstring(archive.read(mesh_name)), asset["id"], profile, part, wrap)
            actual = volume["triangle_bindings"]
            materials = json.loads(archive.read(ROOT+"materials.json"))["physical_filaments"]
            palette = volume["zones"][0]["palette"]
            if (archive.testzip() or settings["printer_settings_id"] != machine
                    or settings["filament_type"] != [material]*len(colors)
                    or settings["filament_colour"] != colors
                    or len(model.findall("plate/model_instance")) != 1
                    or volume["topology_fingerprint"] != mapped["topology_fingerprint"]
                    or volume["topology_fingerprint"] != fingerprint
                    or len(actual) != len(expected)
                    or any(a["triangle_index"] != b["triangle_index"]
                           or a["source"]["texture_asset_ref"] != asset["id"]
                           or any(abs(u-v) > 1e-5 for u,v in zip(a["source"]["uvs"], b["source"]["uvs"], strict=True))
                           for a,b in zip(actual,expected))
                    or [entry["material_ref"] for entry in palette] != [m["id"] for m in materials]
                    or [m["color"] for m in materials] != colors
                    or archive.read(asset["path"][1:]) != pixels):
                raise ValueError("FullSpectrum project verification failed.")
            projects.check_plates(archive,model,bed)
        return final.name, final.read_bytes()
