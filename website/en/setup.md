# Install Case Studio

Case Studio runs on your computer. The project site provides the documentation and default print files.

## Docker Compose

Install Docker Engine with Compose v2 or Docker Desktop in Linux container mode. Download the project from GitHub using **Code → Download ZIP** or clone it, then open a terminal in the folder containing `compose.yaml`.

```sh
docker compose up --build -d
```

Open [Case Studio](http://127.0.0.1:18769). The first build downloads the Linux amd64 slicers and other tools. ARM hosts need amd64 emulation.

Use `docker compose ps` to check the service and `docker compose logs -f studio` to follow its log. If port 18769 is busy, add `FM1_PORT=18770` to a local `.env` file, restart Compose and open [port 18770](http://127.0.0.1:18770).

Save your profile and exports before stopping with `docker compose down`.

## Python and OpenSCAD

Install Python 3.10+ and OpenSCAD 2021.01 or newer. Add `openscad` to your PATH, then run this from the repository root.

```sh
python3 server.py
```

Open [Case Studio](http://127.0.0.1:18769) for universal exports. Use `py -3` on Windows. The Docker setup includes the supported slicers and presets for printer-specific exports.
