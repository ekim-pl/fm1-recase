# <img src="web/mark.svg" width="36" height="36" alt="" align="absmiddle"> FM-1 Recase

[![Docker Compose](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](#run-with-docker)
[![OpenSCAD](https://img.shields.io/badge/CAD-OpenSCAD-F9D72C?logo=openscad&logoColor=black)](fm1.scad)
[![Export formats](https://img.shields.io/badge/Exports-STL%20%7C%203MF%20%7C%20SVG-536DFE)](#configure-and-export)

A parametric, 3D-printable replacement shell for the original M-VAVE FM-1 electronics. Case Studio is a local browser configurator for adjusting dimensions, inspecting the enclosure in 3D, and exporting printable parts or unsliced slicer projects.

[Project website](https://ekim-pl.github.io/fm1-recase/) · [Polska wersja](https://ekim-pl.github.io/fm1-recase/pl/) · [Quick start](#quick-start) · [Fit guide](FIT.md) · [Default print files](export/)

![FM-1 Recase poster showing the upper shell with integrated rear ports and recessed base in an exploded view](website/assets/fm1-recase-poster.webp)

**Prototype.** The default enclosure body is 161.5 × 96.5 × 18.7 mm, excluding the knobs. Check the fit on your own FM-1 before printing the full case or moving the electronics. Start with the [1:1 A4 fit template](export/FM1.svg) to check the front and rear openings.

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

### Optional access from a trusted local network

Set `FM1_LAN_IP` in your local `.env` file to this computer’s Wi-Fi or Ethernet IPv4 address. Run the following command to keep localhost access and also publish Case Studio on that address.

```sh
docker compose -f compose.yaml -f compose.lan.yaml up --build -d
```

Open the configured address on port 18769 or your custom `FM1_PORT`. Anyone who can reach that address can use the generator without signing in. Run `docker compose up -d` to return to localhost only.

### Run without Docker

Install Python 3.10+ and OpenSCAD 2021.01 or newer. Put `openscad` on your PATH, then run this from the repository root. Generation uses the Python standard library.

```sh
python3 server.py
```

Open [Case Studio](http://127.0.0.1:18769) for universal exports. Printer-specific targets appear when the corresponding slicers and stock profiles are found at the Linux installation paths in [projects.py](projects.py). On Windows, use `py -3` in place of `python3`.

## Configure and export

1. Open **Dimensions** to adjust the shell, pad recesses, battery, speaker, electronics or connectors. Click **Rebuild preview**, then inspect the assembly with its knobs, keys, buttons and display. The exploded view shows the two printed parts. Choose **Interior** to inspect the base or **Upper shell** to isolate the top and its integrated port openings. Browsers without WebGL 2 display reference renders of the default profile.
2. Save a profile to reproduce a variant. A full or partial JSON profile can be loaded. Missing dimensions use the defaults. The interface can display inches, while profiles and fit templates use millimeters.
3. Under **Print files**, choose **Universal** for a generic 3MF or select a supported printer and material. Both exports place the upper shell and base on one plate.
4. Choose a ZIP, 3MF, individual STL or 1:1 SVG. The ZIP includes the universal exports, configured OpenSCAD source, CLI generator, dimensions and fit guide. It also includes the printer-specific 3MF when selected.

### Shell artwork and panel graphics

In **Print files → Download format**, select **Shell artwork · FullSpectrum U1 (.3mf)** in Docker or **Shell artwork · Textured OBJ (.zip)**. Choose **Upper shell** or **Recessed base** under **Edit and export**. Each part keeps its own image, placement, colors and coverage while the page is open. WebGL 2 previews both designs together. Download each part separately.

**Face and sides** wraps the image around the outer walls and rounded corners. **Face only** leaves the sides in the background color. With the keyboard edge at the bottom, view the top from above and the base from underneath. Choose PNG, JPEG or WebP up to 20 MiB. Fill, fit or repeat the image, then adjust scale and offsets. Transparent areas use the shell background. **Two colors** maps dark pixels and graphics to the ink color.

For the upper shell, choose **Panel graphics → Outline** or **Studio** for knob labels, opening outlines and an editable project name below the screen. Studio adds dial marks and a name badge. Use the graphics alone or over a photo. They follow the preview dimensions independently of photo placement. Rebuild after dimension edits and check label clearance, especially with larger knobs or less space between the display and keyboard. **Save transparent PNG** saves just the graphics using the current layout and margins.

**Native 3MF** uses the bundled FullSpectrum 0.9.14 CLI and Snapmaker U1 (0.4 mm nozzle, 0.20 mm layers). Choose PLA or PETG and set the colors of the loaded spools. Filament 1 is the shell background. Two-color mode uses filament 2 for dark areas. Full color uses a four-filament palette. The preview shows the source colors, which may differ from printed mixtures. The generator reopens and saves the project in FullSpectrum and checks the embedded image, triangle mapping, palette and plate. Open the resulting project in the matching FullSpectrum release to review the image map, tool assignments and first layers before printing. Regular slicers may ignore the image.

**Textured OBJ** is also available without FullSpectrum installed. Extract the ZIP into one directory. Open `top.obj` or `base.obj` at 100% in [OrcaSlicer FullSpectrum](https://github.com/ratdoux/OrcaSlicer-FullSpectrum/releases) with the matching MTL and PNG beside it. Import the material texture as an image map, choose the printer, assign actual filaments and inspect the first layers before saving a project. The exterior faces down. Use this shell in place of the corresponding plain part.

Both artwork formats contain only the selected part. Use the standard exports for the remaining parts. Ordinary ZIP, STL, 3MF and dimension profiles omit artwork. Keep your original image for further edits. The exported texture is up to 1536 pixels on its longest side, including a 5% background margin on each edge.

| Slicer bundled in Docker | Printer presets |
| --- | --- |
| OrcaSlicer 2.4.2 | Generic Marlin, Anycubic Kobra S1, Snapmaker U1, Snapmaker Artisan |
| Snapmaker Orca FullSpectrum 0.9.14 | Snapmaker U1 (top or base artwork) |
| Snapmaker Orca 2.4.1 | Snapmaker U1, Snapmaker Artisan |
| Anycubic Slicer Next 2.0.0.6 | Anycubic Kobra S1 |

Printer presets offer PLA and PETG for a 0.4 mm nozzle. The server checks the printer, filament, part counts, plate layout, and archive integrity, then reopens the project in its slicer. Review supports, placement and the layer preview in your slicer before generating G-code. Custom builds and the optional interference check can take several minutes.

## Generate from the command line

Open [fm1.scad](fm1.scad) in OpenSCAD to view the assembly, exploded model, print layout or an individual part. For repeatable exports, use [generate.py](generate.py).

```sh
python3 generate.py --out variant --check
python3 generate.py --profile export/profile.json --set dish=0.65 --set foot_seat=0.8 --out variant --check
```

The CLI writes a generic 3MF, two STL files, an A4 SVG and the effective JSON profile. Print one upper shell and one base. Values passed with `--set` override the profile. Use `--openscad` to supply an absolute executable path if needed. If you omit `--out`, the generator writes to `export/` and replaces the bundled default files.

## Development

```sh
python3 -m unittest test_server
python3 -m pip install numpy trimesh networkx
python3 test_export.py
```

The HTTP tests cover profiles, caching, downloads and plate layout. The mesh tests independently check the bundled STL and 3MF geometry. See [website/BUILD.md](website/BUILD.md) for the documentation build and GitHub Pages setup.

## Credits

FM-1 Recase is an independent project by **ekiM**. M-VAVE and FM-1 are names of their respective owner. See the [fit guide](FIT.md#measurement-sources) for measurement references. The 3D viewer uses [Three.js 0.180.0 under the MIT license](web/vendor/three.LICENSE).
