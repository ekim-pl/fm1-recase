# <img src="web/mark.svg" width="36" height="36" alt="" align="absmiddle"> FM-1 Recase

[![Docker Compose](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](#run-with-docker)
[![OpenSCAD](https://img.shields.io/badge/CAD-OpenSCAD-F9D72C?logo=openscad&logoColor=black)](fm1.scad)
[![Export formats](https://img.shields.io/badge/Exports-STL%20%7C%203MF%20%7C%20SVG-536DFE)](#configure-and-export)

A parametric, 3D-printable replacement shell for the original M-VAVE FM-1 electronics. Case Studio is a local browser configurator for adjusting dimensions, inspecting the enclosure in 3D, and exporting printable parts or unsliced slicer projects.

[Project website](https://ekim-pl.github.io/fm1-recase/) · [Polska wersja](https://ekim-pl.github.io/fm1-recase/pl/) · [Quick start](#quick-start) · [Fit guide](FIT.md) · [Default print files](export/)

![FM-1 Recase poster showing the upper shell, recessed base, orange rear insert and feet in an exploded view](website/assets/fm1-recase-poster.webp)

**Prototype.** The default enclosure body is 161.5 × 96.5 × 18.7 mm, excluding the knobs and feet. Check the fit on your own FM-1 before printing the full case or moving the electronics. Start with the [1:1 A4 fit template](export/FM1.svg) and [rear insert](export/ports.stl).

[Assembled](views/front.png) · [Exploded](views/parts.png) · [Interior](views/inside.png) · [Rear ports](views/rear.png) · [Underside](views/under.png)

## Quick start

### Run with Docker

Install Docker Engine with Compose v2 or Docker Desktop in Linux container mode. Download the project from GitHub using **Code → Download ZIP** or clone it, then open a terminal in the folder containing `compose.yaml`.

```sh
docker compose up --build -d
```

Open [Case Studio](http://127.0.0.1:18769). The first build downloads OpenSCAD and the bundled slicers for Linux amd64. ARM hosts need amd64 emulation. Compose binds the service to localhost.

- Check startup with `docker compose ps` or follow the log with `docker compose logs -f studio`.
- If port 18769 is busy, put `FM1_PORT=18770` in a local `.env` file next to `compose.yaml` and open [port 18770](http://127.0.0.1:18770) after restarting.
- Save your profiles and downloads before stopping with `docker compose down`. The last ten custom builds are cached for the life of the server.

### Run without Docker

Install Python 3.10+ and OpenSCAD 2021.01 or newer. Put `openscad` on your PATH, then run this from the repository root. Generation uses the Python standard library.

```sh
python3 server.py
```

Open [Case Studio](http://127.0.0.1:18769) for universal exports. Printer-specific targets appear when the corresponding slicers and stock profiles are found at the Linux installation paths in [projects.py](projects.py). On Windows, use `py -3` in place of `python3`.

## Configure and export

1. Open **Dimensions** to adjust the shell, feet, battery, speaker, electronics or connectors. Click **Rebuild preview**, then inspect the assembly, exploded view, interior, rear ports and underside. Browsers without WebGL 2 display reference renders of the default profile.
2. Save a profile to reproduce a variant. A full or partial JSON profile can be loaded. Missing dimensions use the defaults. The interface can display inches, while profiles and fit templates use millimeters.
3. Under **Print files**, choose **Universal** for a generic seven-part 3MF or a supported printer for a two-plate project. Plate one contains the top and base. Plate two contains the rear insert and four feet.
4. Choose a ZIP, 3MF, individual STL or 1:1 SVG. The ZIP includes the universal exports, configured OpenSCAD source, CLI generator, dimensions and fit guide. It also includes the printer-specific 3MF when selected.

| Slicer bundled in Docker | Printer presets |
| --- | --- |
| OrcaSlicer 2.4.2 | Generic Marlin, Anycubic Kobra S1, Snapmaker U1, Snapmaker Artisan |
| Snapmaker Orca 2.4.1 | Snapmaker U1, Snapmaker Artisan |
| Anycubic Slicer Next 2.0.0.6 | Anycubic Kobra S1 |

Printer presets offer PLA and PETG for a 0.4 mm nozzle. The server checks the printer, filament, part counts, plate layout, and archive integrity, then reopens the project in its slicer. Review supports, placement and the layer preview in your slicer before generating G-code. Custom builds and the optional interference check can take several minutes.

## Generate from the command line

Open [fm1.scad](fm1.scad) in OpenSCAD to view the assembly, exploded model, print layout or an individual part. For repeatable exports, use [generate.py](generate.py).

```sh
python3 generate.py --out variant --check
python3 generate.py --profile export/profile.json --set dish=0.65 --set foot_h=3.3 --out variant --check
```

The CLI writes a generic 3MF, four STL files, an A4 SVG and the effective JSON profile. Print four copies of `foot.stl` when using individual STLs. Values passed with `--set` override the profile. Use `--openscad` to supply an absolute executable path if needed. If you omit `--out`, the generator writes to `export/` and replaces the bundled default files.

## Development

```sh
python3 -m unittest test_server
python3 -m pip install numpy trimesh networkx
python3 test_export.py
```

The HTTP tests cover profiles, caching, downloads and plate layout. The mesh tests independently check the bundled STL and 3MF geometry. See [website/BUILD.md](website/BUILD.md) for the documentation build and GitHub Pages setup.

## Credits

FM-1 Recase is an independent project by **ekiM**. M-VAVE and FM-1 are names of their respective owner. See the [fit guide](FIT.md#measurement-sources) for measurement references. The 3D viewer uses [Three.js 0.180.0 under the MIT license](web/vendor/three.LICENSE).
