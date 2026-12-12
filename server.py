"""Loopback HTTP interface to the FM-1 generator. No printer control."""
import argparse
from collections import OrderedDict
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import mimetypes
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
import threading
from urllib.parse import urlsplit
from zipfile import ZipFile, ZIP_DEFLATED

import generate
import projects

ROOT = generate.HERE
EXPORTS = ("FM1.3mf", "FM1.svg", "profile.json", *(n+".stl" for n in generate.PARTS))
STATIC = {"/": ROOT/"web/index.html", "/guide": ROOT/"README.md", "/fit": ROOT/"FIT.md"}
for directory in ("web", "views"):
    for file in (ROOT/directory).rglob("*"):
        if file.is_file() and file.suffix in {".js", ".css", ".png", ".svg", ".LICENSE"}:
            STATIC["/"+file.relative_to(ROOT).as_posix()] = file


class Studio:
    def __init__(self, work):
        self.work = work
        self.cache = OrderedDict()
        self.lock = threading.Lock()
        self.default = ROOT/"export"
        self.ready = (all((self.default/f).is_file() for f in EXPORTS)
                      and json.loads((self.default/"profile.json").read_text()) == generate.DEFAULTS)

    def model(self, changes, check):
        if not isinstance(changes, dict) or type(check) is not bool:
            raise ValueError("Expected a JSON profile and a Boolean check flag.")
        params, source = generate.configure(changes)
        if not check and params == generate.DEFAULTS and self.ready:
            return "default", self.default, source
        key = hashlib.sha256(source.encode()).hexdigest()[:24]
        if key in self.cache and (not check or self.cache[key]):
            self.cache.move_to_end(key)
        else:
            folder = self.work/key
            try:
                generate.generate(folder, params, "openscad", check)
            except Exception:
                if key not in self.cache:
                    shutil.rmtree(folder, ignore_errors=True)
                raise
            self.cache[key] = check
            if len(self.cache) > 10:
                old, _ = self.cache.popitem(last=False)
                shutil.rmtree(self.work/old)
        return key, self.work/key, source

    def request(self, route, payload):
        key, folder, source = self.model(payload.get("profile", {}), payload.get("check", False))
        if route == "/api/model":
            return None, {"key": key}
        kind = payload.get("format")
        target = payload.get("printer", "universal")
        if kind in EXPORTS:
            return kind, (folder/kind).read_bytes()
        if kind not in ("project", "zip"):
            raise ValueError("Unknown format.")
        native = None
        if target != "universal":
            native = projects.project(folder, target, payload.get("material"))
        if kind == "project":
            return native or ("FM1.3mf", (folder/"FM1.3mf").read_bytes())
        stream = io.BytesIO()
        with ZipFile(stream, "w", ZIP_DEFLATED) as z:
            for filename in EXPORTS:
                z.write(folder/filename, filename)
            if native:
                z.writestr(*native)
            z.writestr("fm1.scad", source)
            z.write(ROOT/"check.scad", "check.scad")
            z.write(ROOT/"generate.py", "generate.py")
            z.write(ROOT/"FIT.md", "FIT.md")
            z.write(ROOT/"web/mark.svg", "web/mark.svg")
        return f"FM1-{target}.zip", stream.getvalue()


class Handler(BaseHTTPRequestHandler):
    def send(self, body, filename=None, status=200, attachment=False):
        if filename is None:
            data = json.dumps(body).encode()
            mime = "application/json"
        else:
            data = body
            mime = {".md": "text/plain; charset=utf-8", ".3mf": "model/3mf",
                    ".stl": "model/stl", ".js": "text/javascript"}.get(
                        Path(filename).suffix, mimetypes.guess_type(filename)[0] or "application/octet-stream")
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
        if attachment:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/health":
            ok = bool(shutil.which("openscad"))
            return self.send({"ready": ok}, status=200 if ok else 503)
        if path == "/api/config":
            return self.send(dict(defaults=generate.DEFAULTS, targets=projects.options(),
                                  materials=projects.MATERIALS))
        file = STATIC.get(path)
        match = re.fullmatch(r"/models/(default|[a-f0-9]{24})/([a-z]+\.stl)", path)
        if match and match[2] in EXPORTS:
            studio = self.server.studio
            file = (studio.default if match[1] == "default" else studio.work/match[1]) / match[2]
        if not file or not file.is_file():
            return self.send({"error": "File not found. Rebuild the preview."}, status=404)
        return self.send(file.read_bytes(), file.name)

    def do_POST(self):
        if self.path not in ("/api/model", "/api/download"):
            return self.send({"error": "Unknown endpoint."}, status=404)
        origin = self.headers.get("Origin")
        if self.headers.get_content_type() != "application/json" or (
                origin and origin != "http://" + self.headers.get("Host", "")):
            return self.send({"error": "Use the local studio to submit JSON."}, status=403)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 32768:
                raise ValueError("Send a profile of up to 32 KiB.")
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                raise ValueError("Expected a JSON object.")
            studio = self.server.studio
            if not studio.lock.acquire(blocking=False):
                return self.send({"error": "Another export is running. Please retry shortly."}, status=409)
            try:
                filename, result = studio.request(self.path, payload)
            finally:
                studio.lock.release()
            self.send(result, filename, attachment=bool(filename))
        except (ValueError, RecursionError, TypeError, OverflowError) as error:
            self.send({"error": str(error)[:1200]}, status=400)
        except subprocess.TimeoutExpired:
            self.send({"error": "The tool timed out. Check the dimensions and try again."}, status=504)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as error:
            self.log_error("%r", error)
            self.send({"error": "Export failed. See the studio service log for details."}, status=500)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--host", default="127.0.0.1")
    cli.add_argument("--port", type=int, default=18769)
    args = cli.parse_args()
    with TemporaryDirectory(prefix="fm1-studio-") as work:
        with ThreadingHTTPServer((args.host, args.port), Handler) as server:
            server.studio = Studio(Path(work))
            print(f"FM-1 Recase Studio listening on {args.host}:{args.port}", flush=True)
            server.serve_forever()
