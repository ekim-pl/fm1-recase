# <img src="web/mark.svg" width="36" height="36" alt="" align="absmiddle"> FM-1 Recase

[![Docker Compose](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](#run-case-studio)
[![OpenSCAD](https://img.shields.io/badge/CAD-OpenSCAD-F9D72C?logo=openscad&logoColor=black)](fm1.scad)
[![Print files](https://img.shields.io/badge/Print%20files-STL%20%7C%203MF%20%7C%20SVG-536DFE)](#default-print-files)

FM-1 Recase is a parametric replacement enclosure for the original M-VAVE FM-1 electronics. It prints in two parts. The upper shell includes the rear port openings, and the recessed base includes the PCB mounts, battery guides, speaker grille, and recesses for optional adhesive pads.

[Project website](https://ekim-pl.github.io/fm1-recase/) · [Fit guide](FIT.md) · [OpenSCAD source](fm1.scad)

![FM-1 Recase poster with the upper shell and recessed base shown apart](website/assets/fm1-recase-poster.webp)

[Assembled FM-1](views/front.png) · [Exploded](views/parts.png) · [Interior](views/inside.png) · [Upper shell](views/top.png)

## Default print files

| File | Contents |
| --- | --- |
| [FM1.3mf](export/FM1.3mf) | Both parts on one plate in a universal, unsliced project |
| [top.stl](export/top.stl) | Upper shell with integrated rear ports |
| [base.stl](export/base.stl) | Recessed base |
| [foot.stl](export/foot.stl) | Optional TPU foot. Print four copies. |
| [FM1.svg](export/FM1.svg) | 1:1 A4 fit template with front and rear openings and the six screw centers |
| [profile.json](export/profile.json) | Dimensions used for these exports |

The prototype body measures **161.5 × 96.5 × 18.7 mm**, excluding the controls. Print the fit template at **100% / Actual Size** and check its 50 mm scale bar. Compare the openings and screw centers with your unit before printing. Dry-fit the PCB in the printed upper shell before closing the case. [Fit and measurement guide](FIT.md)

For the optional feet, slice the foot STL separately using your printer’s TPU profile. Print four copies with the wide, flat face on the bed. Bond that face into the recesses in the base. The default foot is Ø13.6 × 3.75 mm and sits 2.9 mm below the rim with a 0.15 mm adhesive layer.

## Run Case Studio

Case Studio is the local browser configurator and print file generator. GitHub Pages hosts the documentation and default downloads.

### Docker Compose

Install Docker Engine with Compose v2 or Docker Desktop in Linux container mode. Clone the project or download the ZIP from GitHub. Run the command below from the directory containing `compose.yaml`.

```sh
docker compose up --build -d
```

Open [Case Studio](http://127.0.0.1:18769). The first build downloads OpenSCAD and the bundled slicers for Linux amd64. ARM hosts need amd64 emulation.

Use `docker compose ps` to check the service or `docker compose logs -f studio` to follow its log. If port 18769 is busy, set `FM1_PORT=18770` in a local `.env` file and reopen the service on port 18770. Save your exports before stopping it with `docker compose down`.

For trusted LAN access, set `FM1_LAN_IP` in `.env` to the host's local IPv4 address and run `docker compose -f compose.yaml -f compose.lan.yaml up --build -d`. Anyone who can reach that address can use the generator. Run `docker compose up -d` to return to localhost access.

### Python and OpenSCAD

Install Python 3.10+ and OpenSCAD 2021.01 or later. Put `openscad` on your PATH and start Case Studio from the repository root.

```sh
python3 server.py
```

Open [Case Studio](http://127.0.0.1:18769). Use `py -3` on Windows. The standard-library setup provides universal exports. A printer-specific option appears when Case Studio finds its slicer executable and preset directory. The Docker image includes these dependencies. [Slicer paths](projects.py)

## Configure and export

1. Open **Dimensions** and adjust the shell or component measurements. Click **Rebuild preview**.
2. Use **Assembly** to see the FM-1 with its controls and TPU feet. **Exploded** separates the shell halves and the four feet, **Interior** isolates the base, and **Upper shell** isolates the top. WebGL 2 enables interactive rotation and zoom. Other browsers show default reference renders.
3. Save a JSON profile to reproduce the variant. Missing settings in a loaded profile take their default values. Saved profiles and SVG dimensions use millimeters.
4. Open **Print files**. Choose **Universal** for a generic 3MF, or select a printer and material for a slicer-specific project. **Complete package (.zip)** includes the universal files, optional foot STL, configured OpenSCAD source, generator, and fit guide. With a printer selected it also includes the matching 3MF.

| Bundled slicer | Printer presets |
| --- | --- |
| OrcaSlicer 2.4.2 | Generic Marlin, Kobra S1, Snapmaker U1, Snapmaker Artisan |
| Snapmaker Orca 2.4.1 | Snapmaker U1, Snapmaker Artisan |
| Anycubic Slicer Next 2.0.0.6 | Kobra S1 |

These projects use PLA or PETG and a 0.4 mm nozzle. Review bed placement, supports, and the layer preview in the selected slicer before generating G-code. Custom builds and the optional interference check can take several minutes.

### Shell artwork

Under **Download format**, choose **Shell artwork · Textured OBJ (.zip)** or **Shell artwork · FullSpectrum U1 (.3mf)**. Choose the upper shell or base, then apply an image to its face or wrap it around the sides. The upper shell also supports **Outline** and **Studio** panel graphics, with a transparent PNG export.

The FullSpectrum U1 export uses the bundled FullSpectrum 0.9.14 CLI and provides an editable image map for the selected shell half. The textured OBJ ZIP contains an OBJ, MTL, and PNG. Keep those files together when opening the OBJ at 100% in FullSpectrum. Print the other half from a standard export or export its artwork separately. [Artwork controls and export details](website/en/configure.md#shell-artwork)

## Generate from the command line

Open [fm1.scad](fm1.scad) in OpenSCAD to inspect the assembly, exploded view, individual parts, or print layout. Use the CLI to generate repeatable exports and optionally check the component envelopes for interference.

```sh
python3 generate.py --out variant --check
python3 generate.py --profile export/profile.json --set dish=0.65 --out variant --check
```

The generator writes STLs for both shell halves and the optional TPU foot, a universal 3MF, an A4 SVG, and the effective JSON profile. `--set KEY=JSON` overrides a profile value. Use `--openscad` to supply a different executable. Without `--out`, the generator writes to `export/` and replaces the bundled defaults.

## Development

```sh
python3 -m pip install numpy trimesh networkx
python3 -m unittest test_export test_server
```

The tests cover the bundled meshes, rear openings, profiles, downloads, and plate layout. The FullSpectrum round-trip test requires the bundled CLI. [Build the documentation locally](website/BUILD.md)

## Credits

FM-1 Recase is an independent project by **ekiM**. M-VAVE and FM-1 are names of their respective owner. See the [fit guide](FIT.md#measurement-sources) for the measurement sources and the [Three.js license](web/vendor/three.LICENSE) for the viewer dependency.
