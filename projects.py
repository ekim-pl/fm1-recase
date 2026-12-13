"""Generate unsliced 3MF projects from installed system presets only."""
from dataclasses import dataclass
from functools import lru_cache
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from generate import load_stl


@dataclass(frozen=True)
class Backend:
    name: str
    executable: str
    root: Path


ORCA = Backend("OrcaSlicer", "/opt/orca/AppRun", Path("/opt/orca/resources/profiles"))
SNAP = Backend("Snapmaker Orca", "/opt/snapmaker/AppRun", Path("/opt/snapmaker/resources/profiles"))
FULL = Backend("FullSpectrum", "/opt/fullspectrum/AppRun", Path("/opt/fullspectrum/resources/profiles"))
NEXT = Backend("Anycubic Slicer Next", "/usr/bin/AnycubicSlicerNext",
               Path("/usr/share/AnycubicSlicerNext/resources/profiles"))
PRINTERS = {
    "marlin": ("Generic Marlin", "Custom", "MyMarlin 0.4 nozzle", 250),
    "s1": ("Kobra S1", "Anycubic", "Anycubic Kobra S1 0.4 nozzle", 250),
    "u1": ("Snapmaker U1", "Snapmaker", "Snapmaker U1 (0.4 nozzle)", 270),
    "artisan": ("Snapmaker Artisan", "Snapmaker", "Snapmaker Artisan (0.4 nozzle)", 400),
}
TARGETS = {
    "orca-marlin": ORCA, "orca-s1": ORCA, "orca-u1": ORCA, "orca-artisan": ORCA,
    "next-s1": NEXT, "snap-u1": SNAP, "snap-artisan": SNAP,
}
MATERIALS = ("PLA", "PETG")


@lru_cache(maxsize=256)
def preset(root, vendor, kind, name, parents=()):
    if name in parents:
        raise ValueError(f"Circular preset inheritance at {name}")
    path = root / vendor / kind / (name + ".json")
    if not path.is_file():
        # Orca stores common parents in e.g. OrcaFilamentLibrary/filament/base.
        choices = [p for p in (root/vendor/kind).rglob("*.json") if p.stem == name]
        if len(choices) != 1:
            raise ValueError(f"Expected one {kind} preset for {name}, found {len(choices)}")
        path = choices[0]
    values = json.loads(path.read_text(encoding="utf-8-sig"))
    parent = values.get("inherits")
    if parent:
        values = preset(root, vendor, kind, parent, (*parents, name)) | values
    return values | {"inherits": ""}


def profiles(target, material):
    if (target not in TARGETS and target != "full-u1") or material not in MATERIALS:
        raise ValueError("Choose a supported printer and material.")
    backend = FULL if target == "full-u1" else TARGETS[target]
    printer = target.split("-")[1]
    _, vendor, machine, bed = PRINTERS[printer]
    process = f"0.20mm Standard @{machine}"
    if printer == "marlin":
        process = "0.20mm Standard @MyMarlin"
    if printer == "artisan" or target == "orca-u1":
        process = f"0.20 Standard @{machine}"
    library = vendor
    if backend == NEXT:
        filament = f"Anycubic {material} @{machine}"
    elif printer == "artisan":
        filament = f"Snapmaker Dual {material}" if backend == ORCA else f"Snapmaker {material} @Dual"
    elif backend in (SNAP, FULL):
        filament = f"Generic {material}"
    else:
        library, filament = "OrcaFilamentLibrary", f"Generic {material} @System"
    data = {
        "machine": preset(backend.root, vendor, "machine", machine),
        "process": preset(backend.root, vendor, "process", process),
        "filament": preset(backend.root, library, "filament", filament),
    }
    if data["filament"].get("filament_type") != [material]:
        raise ValueError("Unexpected filament in system preset.")
    if target in ("snap-u1", "full-u1"):
        # The Snapmaker CLI needs defaults omitted in its U1 preset.
        data["process"] = dict(brim_type="no_brim", curr_bed_type="Textured PEI Plate",
                               nozzle_diameter=["0.4"]*4, support_remove_small_overhang="1") | data["process"]
    return backend, machine, bed, data


def options():
    result = []
    for target, backend in TARGETS.items():
        name = PRINTERS[target.split("-")[1]][0]
        if os.access(backend.executable, os.X_OK) and backend.root.is_dir():
            result.append({"id": target, "label": name, "slicer": backend.name})
    return result


def layout(folder, bed, named):
    # CLI positions translate the original STL origin, which varies by part.
    sizes = {}
    plates = []
    for title, parts in (("Enclosure", ["top", "base"]), ("Rear insert and feet", ["ports"] + ["foot"]*4)):
        items = []
        x = y = 12.0
        row = 0
        for part in parts:
            path = folder / (part + ".stl")
            if part not in sizes:
                points, _ = load_stl(path)
                xs, ys, _ = zip(*points)
                sizes[part] = min(xs), min(ys), max(xs)-min(xs), max(ys)-min(ys)
            xmin, ymin, width, depth = sizes[part]
            if x+width > bed-12:
                x, y, row = 12., y+row+8, 0
            if x+width > bed-12 or y+depth > bed-12:
                raise ValueError(f"The {part} does not fit on this plate. Use the universal export.")
            items.append(dict(path=str(path), count=1, filaments=[1],
                              pos_x=[x-xmin], pos_y=[y-ymin], pos_z=[0]))
            x += width+8
            row = max(row, depth)
        # Anycubic Next requires empty plate names in its CLI.
        plates.append(dict(plate_name=title if named else "", need_arrange=False, objects=items))
    return {"plates": plates}


def check_plates(archive, metadata, bed):
    """Validate the actual serialized vertices in each plate's local frame."""
    root = ET.fromstring(archive.read("3D/3dmodel.model"))
    objects = {o.get("id"): o for o in root.findall("{*}resources/{*}object")}
    items = {i.get("objectid"): i for i in root.findall("{*}build/{*}item")}

    def translation(node):
        matrix = [float(v) for v in node.get("transform").split()]
        if matrix[:9] != [1,0,0,0,1,0,0,0,1]:
            raise ValueError("Unexpected rotation or scale in exported project.")
        return matrix[9:]

    for index, plate in enumerate(metadata.findall("plate")):
        boxes = []
        for instance in plate.findall("model_instance"):
            key = instance.find("metadata[@key='object_id']").get("value")
            component = objects[key].find("{*}components/{*}component")
            path = next(v for k,v in component.items() if k.endswith("}path"))
            vertices = ET.fromstring(archive.read(path.lstrip("/"))).findall(".//{*}vertex")
            offset = [a+b for a,b in zip(translation(items[key]), translation(component))]
            # Orca and its forks place plate 2 one bed plus a 20% gap to the right.
            offset[0] -= index * bed * 1.2
            bounds = []
            for axis, delta in zip("xyz", offset):
                points = [float(v.get(axis))+delta for v in vertices]
                bounds.append((min(points), max(points)))
            if abs(bounds[2][0]) > .01 or any(lo < -.01 or hi > bed+.01 for lo,hi in bounds[:2]):
                raise ValueError(f"Object outside plate {index+1}: {bounds}")
            for other in boxes:
                if all(a < d and c < b for (a,b),(c,d) in zip(bounds[:2], other[:2])):
                    raise ValueError(f"Overlapping parts on plate {index+1}.")
            boxes.append(bounds)


def project(folder, target, material):
    backend, machine, bed, data = profiles(target, material)
    with TemporaryDirectory(prefix="fm1-project-") as directory:
        work = Path(directory)
        plan = layout(folder.resolve(), bed, backend != NEXT)
        for key, value in (data | {"plan": plan}).items():
            (work / f"{key}.json").write_text(json.dumps(value))

        def run(*args):
            result = subprocess.run([backend.executable, "--datadir", str(work/"config"), *args],
                                    cwd=work, capture_output=True, timeout=150, text=True, errors="replace")
            if result.returncode:
                print((result.stdout+result.stderr)[-1800:], flush=True)
                raise ValueError(f"{backend.name} failed (exit {result.returncode}). Check the service log.")
            return result.stdout

        path = work / f"FM1-{target}-{material}.3mf"
        run("--load-settings", f"{work}/machine.json;{work}/process.json",
            "--load-filaments", str(work/"filament.json"), "--load-assemble-list", str(work/"plan.json"),
            "--export-3mf", str(path))
        with ZipFile(path) as archive:
            model = ET.fromstring(archive.read("Metadata/model_settings.config"))
            settings = json.loads(archive.read("Metadata/project_settings.config"))
            counts = [len(plate.findall("model_instance")) for plate in model.findall("plate")]
            if (archive.testzip() or counts != [2, 5] or settings["printer_settings_id"] != machine
                    or settings["filament_type"] != [material]):
                raise ValueError("3MF verification failed. Check the plate count, printer and material.")
            check_plates(archive, model, bed)
        info = run("--allow-newer-file", "--info", str(path))
        if info.count("manifold = yes") != 7:
            raise ValueError("The slicer could not reopen all seven solid parts.")
        return path.name, path.read_bytes()
