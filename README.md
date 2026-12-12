# FM-1 Recase Studio

English web configurator for a printable M-VAVE FM-1 enclosure. Use the actual STL meshes to review a variant, export a full-size fit template and download printable parts or unsliced slicer projects. Read [the fit guide](FIT.md) before mounting the original electronics.

![Exploded enclosure](views/parts.png)

## Start with Docker Compose

Install Docker Engine with Compose v2 or Docker Desktop using Linux containers. In the directory containing compose.yaml, run

```sh
docker compose up --build -d
```

Open [Recase Studio](http://127.0.0.1:18769). The first build needs internet access to install the Linux amd64 tools. Other architectures need amd64 emulation. The service runs as an unprivileged user, binds to loopback and uses no host slicer profiles or printer connections. The viewer includes Three.js 0.180.0 locally under its [MIT license](web/vendor/three.LICENSE).

Use `docker compose logs -f studio` to follow the server log and `docker compose down` to stop. If the port is occupied, set `FM1_PORT=18770` in a local .env file and use that port in the URL. Save profiles and downloads before stopping. The last ten custom builds are cached temporarily inside the running server.

## Configure and export

1. Drag the model, use arrow keys or choose Assembly, Exploded, Interior, Rear ports or Underside. Use the wheel or zoom controls. Preview colors affect only the viewer. Browsers without WebGL 2 display reference renders of the default profile.
2. Open Dimensions to change the shell, feet, battery, speaker, electronics or connectors. Click Rebuild preview. Dimensions can be displayed in inches. Profile JSON and the fit template always use millimeters. Load profile accepts a full or partial JSON object. Missing fields take their default values.
3. Choose Print files and a printer. Universal produces one generic seven-part 3MF. A machine preset uses the selected slicer to create two plates, one for the top and base, the other for the insert and four feet. PLA and PETG are available with 0.4 mm presets. Verify the intended machine, material, supports and plate placement in your slicer.
4. Choose a ZIP, 3MF, individual STL or 1:1 SVG template. The ZIP includes all universal exports, the current OpenSCAD source, CLI generator, measurements, fit guide and optional native 3MF. Enable the interference check for an extra geometry test. Custom CAD builds can take several minutes. The app does not slice G-code or start a printer.

| Included slicer | Printer presets |
| --- | --- |
| OrcaSlicer 2.4.2 | Generic Marlin, Anycubic Kobra S1, Snapmaker U1, Snapmaker Artisan |
| Snapmaker Orca 2.4.1 | Snapmaker U1, Snapmaker Artisan |
| Anycubic Slicer Next 2.0.0.6 | Anycubic Kobra S1 |

OpenSCAD generates the meshes. Each native project uses the selected slicer's bundled profiles. The server verifies printer, filament, instance counts, plate bounds, spacing and archive integrity, then reopens the project with that slicer. Review and export the final print file in the vendor GUI, especially for Anycubic.

## Files and command line

The [default export](export/) contains FM1.3mf, top.stl, base.stl, ports.stl, foot.stl (print four), FM1.svg and profile.json. See the [front](views/front.png), [rear](views/rear.png), [interior](views/inside.png) and [underside](views/under.png).

Python 3.10+ and OpenSCAD 2021.01 or newer are sufficient for universal files. No pip dependencies are required for generation. On Windows use `py -3` and supply the absolute path with `--openscad` if necessary.

```sh
python3 generate.py --check
python3 generate.py --profile export/profile.json --set dish=0.65 --set foot_h=3.3 --set 'battery=[38.4,30,62,38,7.3]' -o variant --check
```

The first command replaces files in export. Use -o for separate variants. Values passed with --set take precedence. Open fm1.scad directly to choose assembly, exploded, layout or a printable part. The server can also run with `python3 server.py` for local universal exports. Native targets are detected at the Linux installation paths in projects.py.

For development, run `python3 test_export.py` with numpy, trimesh and networkx installed. It independently checks 3MF transforms and STL geometry. Run `python3 -m unittest test_server` for the HTTP and configuration tests.
