#!/usr/bin/env python3
"""Export an FM-1 enclosure using Python 3.10+ and OpenSCAD. No pip dependencies."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import struct
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
PARTS = ("base", "top", "ports", "foot")
SOURCE = (HERE / "fm1.scad").read_text(encoding="utf-8")
FIELDS = re.compile(r"^(\w+) = ([^;\n]+);", re.M)
DEFAULTS = {k: json.loads(v) for k, v in FIELDS.findall(SOURCE.split("/* [Hidden]")[0])
            if k != "part"}


def configure(changes):
    def validate(key, v, model):
        if isinstance(model, list):
            if not isinstance(v, list) or len(v) != len(model):
                raise ValueError(f"{key} requires {len(model)} entries")
            for item, ref in zip(v, model):
                validate(key, item, ref)
        elif isinstance(model, bool):
            if type(v) is not bool:
                raise ValueError(f"{key} requires true or false")
        elif type(v) not in (int, float):
            raise ValueError(f"{key} requires a number")

    for key, value in changes.items():
        if key not in DEFAULTS:
            raise ValueError(f"Unknown parameter {key}")
        validate(key, value, DEFAULTS[key])
    params = DEFAULTS | changes

    def replace(match):
        key = match[1]
        if key not in params:
            return match[0]
        return f"{key} = {json.dumps(params[key], allow_nan=False)};"

    return params, FIELDS.sub(replace, SOURCE)


def load_stl(path):
    data = path.read_bytes()
    count, = struct.unpack_from("<I", data, 80)
    if not count or len(data) != 84 + 50 * count:
        raise ValueError(f"{path.name} — expected binary STL")
    ids, faces, edges = {}, [], Counter()
    for row in struct.iter_unpack("<12x9f2x", data[84:]):
        a, b, c = (row[i:i+3] for i in (0, 3, 6))
        i, j, k = (ids.setdefault(p, len(ids)) for p in (a, b, c))
        faces.append((i, j, k))
        edges.update([(i, j), (j, k), (k, i)])
    if any(i == j or n != 1 or edges[j, i] != 1 for (i, j), n in edges.items()):
        raise ValueError(f"{path.name} — inconsistent mesh edges")
    if abs(min(p[2] for p in ids)) > 0.0001:
        raise ValueError(f"{path.name} — part does not rest on Z=0")
    return list(ids), faces


def write_3mf(folder):
    model = ET.Element("model", unit="millimeter",
                       xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02")
    ET.SubElement(model, "metadata", name="Title").text = "FM-1"
    resources = ET.SubElement(model, "resources")
    build = ET.SubElement(model, "build")
    y = 0
    for i, name in enumerate(PARTS, 1):
        points, faces = load_stl(folder / (name + ".stl"))
        obj = ET.SubElement(resources, "object", id=str(i), type="model", name=name)
        mesh = ET.SubElement(obj, "mesh")
        vertices = ET.SubElement(mesh, "vertices")
        triangles = ET.SubElement(mesh, "triangles")
        for a, b, c in points:
            ET.SubElement(vertices, "vertex", x=f"{a:.9g}", y=f"{b:.9g}", z=f"{c:.9g}")
        for a, b, c in faces:
            ET.SubElement(triangles, "triangle", v1=str(a), v2=str(b), v3=str(c))
        xs, ys, zs = zip(*points)
        if name == "ports":
            last_row = y
            start = max(xs)-min(xs)+7
        for copy in range(4 if name == "foot" else 1):
            x = start + copy * (max(xs)-min(xs)+7) if name == "foot" else 0
            row = last_row if name == "foot" else y
            shift = (x-min(xs), row-min(ys), -min(zs))
            transform = "1 0 0 0 1 0 0 0 1 " + " ".join(f"{n:.9g}" for n in shift)
            ET.SubElement(build, "item", objectid=str(i), transform=transform)
        y += max(ys) - min(ys) + 7

    with ZipFile(folder / "FM1.3mf", "w", ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", """<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>""")
        z.writestr("_rels/.rels", """<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel" Target="/3D/3dmodel.model"/>
</Relationships>""")
        z.writestr("3D/3dmodel.model", ET.tostring(model, encoding="utf-8", xml_declaration=True))


def template(p, path):
    w, d, gap = p["width"], p["depth"], p["gap"]
    sheet_w, sheet_h = max(210, w+32), max(297, 2*d+102)
    cx = sheet_w/2
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=f"{sheet_w}mm",
                      height=f"{sheet_h}mm", viewBox=f"0 0 {sheet_w} {sheet_h}")
    black, blue, red = "#1c2a36", "#03698c", "#b93823"

    def label(x, y, msg, size=3, color=black):
        ET.SubElement(root, "text", x=str(x), y=str(y), fill=color,
                      style=f"font: bold {size}px sans-serif").text = msg

    def rect(g, b, extra=0, color=black):
        x, y, a, h, r = b
        ET.SubElement(g, "rect", x=str(x-a/2-extra), y=str(y-h/2-extra),
                      width=str(a+2*extra), height=str(h+2*extra), rx=str(r+extra), stroke=color)

    def mark(g, x, y, diameter, color=red):
        ET.SubElement(g, "circle", cx=str(x), cy=str(y), r=str(diameter/2), stroke=color)
        ET.SubElement(g, "path", d=f"M{x-2.5} {y}h5 M{x} {y-2.5}v5", stroke=color)

    def view(x, y):
        return ET.SubElement(root, "g", transform=f"translate({x} {y}) scale(1 -1)",
                             fill="none", **{"stroke-width": "0.18"})

    label(16, 15, "FM-1    /    FIT TEMPLATE     1:1", 5)
    label(16, 22, "Print at 100% with scaling disabled. Check the 50 mm line.", 2.8)
    ET.SubElement(root, "path", d=f"M{sheet_w-66} 14v4m0 -2h50m0 -2v4", stroke=black,
                  **{"stroke-width": "0.25"})
    label(sheet_w-46, 13, "50 mm")
    for n, title in enumerate(("01    PANEL  /  top view", "02    PCB  /  knob side")):
        y = 32 + n*(d+13)
        label(16, y, title, 3.2, blue)
        g = view(cx, y+5+d)
        rect(g, (0, d/2, w, d, p["corner"]))
        if n == 0:
            for k in ("glass", "keys", "pads", "oct"):
                rect(g, p[k], gap)
            for x, yy in p["knobs"]:
                mark(g, x, yy, p["knob_d"]+2*gap, blue)
        else:
            rect(g, (0, p["pcb_y"], p["pcb_w"], p["pcb_d"], 6), color=blue)
            for x, yy in p["mounts"]:
                mark(g, x, yy, p["through"])
                dx = 13 if x < -45 else -21 if x > 45 else -4
                dy = (1 if abs(x) > 45 else 6) if yy > d*0.75 else -9
                label(cx+x+dx, y+5+d-yy+dy, f"{x:g} / {yy:g}", 2.4, red)
            mark(g, *p["speaker"], p["speaker_d"], blue)
            for pos in p["feet"]:
                mark(g, *pos, p["foot_d"]+2*gap, "#69777b")
            rect(g, [*p["battery"][:4], 1], color="#598536")
            label(cx+p["battery"][0]-13, y+5+d-p["battery"][1], "Battery", 3, "#598536")
    y = 2*d + 59
    label(16, y, "03    PORTS  /  exterior view", 3.2, blue)
    g = view(50+p["port_x"], y+5+p["port_top"])
    g.set("transform", f'translate({50+p["port_x"]} {y+5+p["port_top"]}) scale(-1 -1)')
    h = p["port_top"]-p["seam"]-p["fit"]
    ET.SubElement(g, "rect", x=str(p["port_x"]-p["port_width"]/2), y=str(p["seam"]),
                  width=str(p["port_width"]), height=str(h), stroke=black)
    for k in ("audio", "midi", "usb", "power", "led"):
        rect(g, p[k], gap)
    label(94, y+9, "Screw centers in red  /  X and Y in mm", 3, red)
    label(94, y+15, "X from center, Y from front edge.")
    label(16, y+28, "The board outline and mounts are estimates. Check the fit before assembly.", 3)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def generate(out, changes, executable, check):
    params, source = configure(changes)
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        (stage / "fm1.scad").write_text(source, encoding="utf-8")

        def render(part):
            command = [executable, "--export-format", "binstl", "-o", part+".stl"]
            if part == "check":
                (stage / "check.scad").write_bytes((HERE / "check.scad").read_bytes())
                command.append("check.scad")
            else:
                command.extend(["-D", f'part="{part}"', "fm1.scad"])
            run = subprocess.run(command, cwd=stage, capture_output=True, text=True, timeout=360)
            if run.returncode or "ERROR:" in run.stderr or "WARNING:" in run.stderr:
                raise ValueError(f"{part}\n{run.stderr}")

        with ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(render, PARTS))
        if check:
            render("check")
            vertices, _ = load_stl(stage / "check.stl")
            if len(vertices) != 8 or any(x < params["width"]-0.001 for x, _, _ in vertices):
                raise ValueError("Interference between parts or component envelopes")
        write_3mf(stage)
        template(params, stage / "FM1.svg")
        (stage / "profile.json").write_text(json.dumps(params, indent=2)+"\n", encoding="utf-8")
        for name in ["FM1.3mf", "FM1.svg", "profile.json", *(n+".stl" for n in PARTS)]:
            (stage / name).replace(out / name)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("-o", "--out", type=Path, default=HERE / "export")
    cli.add_argument("--profile", type=Path, help="Read dimensions from a JSON file")
    cli.add_argument("--set", dest="values", action="append", default=[], metavar="KEY=JSON")
    cli.add_argument("--openscad", default="openscad", help="Executable name or absolute path")
    cli.add_argument("--check", action="store_true", help="Check for interference including the PCB and component envelopes")
    args = cli.parse_args()
    try:
        changes = json.loads(args.profile.read_text(encoding="utf-8")) if args.profile else {}
        if not isinstance(changes, dict):
            raise ValueError("The profile must be a JSON object")
        for entry in args.values:
            name, value = entry.split("=", 1)
            changes[name] = json.loads(value)
        generate(args.out.resolve(), changes, args.openscad, args.check)
    except (OSError, ValueError, subprocess.TimeoutExpired) as err:
        cli.error(str(err))
    print(args.out.resolve())
