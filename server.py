"""Loopback HTTP interface to the FM-1 generator. No printer control."""
import argparse
import base64
import struct
import zlib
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

import fullspectrum
import generate
import projects
import surface

ROOT = generate.HERE
EXPORTS = ("FM1.3mf", "FM1.svg", "profile.json", *(n+".stl" for n in generate.STL_PARTS))
STATIC = {"/": ROOT/"web/index.html", "/guide": ROOT/"README.md", "/fit": ROOT/"FIT.md"}
for directory in ("web", "views"):
    for file in (ROOT/directory).rglob("*"):
        if file.is_file() and file.suffix in {".js", ".css", ".png", ".svg", ".LICENSE"}:
            STATIC["/"+file.relative_to(ROOT).as_posix()] = file


def artwork_pixels(artwork):
    if not isinstance(artwork, dict):
        raise ValueError("Choose an image for the selected part.")
    w, h = artwork.get("width"), artwork.get("height")
    if any(type(n) is not int or not 1 <= n <= 1536 for n in (w, h)):
        raise ValueError("Invalid image dimensions.")
    pixels = base64.b64decode(artwork.get("rgba", ""), validate=True)
    if len(pixels) != w*h*4:
        raise ValueError("Invalid image data.")

    return w, h, pixels


def artwork_files(folder, artwork, part, wrap):
    """Build a single-material OBJ with a reserved strip for unpainted faces."""
    w, h, pixels = artwork_pixels(artwork)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data))

    rows = b"".join(b"\0" + pixels[i:i+w*4] for i in range(0, len(pixels), w*4))
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w,h,8,6,0,0,0))
           + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))

    points, faces = generate.load_stl(folder/f"{part}.stl")
    profile = json.loads((folder/"profile.json").read_text())
    coords, mapped = surface.layout(points, faces, profile, part, wrap)
    lines = [f"mtllib {part}.mtl", f"o {part}", "usemtl Shell"]
    lines.extend("v %.9g %.9g %.9g" % p for p in points)
    lines.extend(f"vt {u:.9g} {1-v:.9g}" for u,v in coords)
    lines.extend(["vt .01 .01", "vt .04 .01", "vt .01 .04"])
    for face, outer in zip(faces,mapped):
        uv = face if outer else range(len(points), len(points)+3)
        lines.append("f " + " ".join(f"{i+1}/{j+1}" for i,j in zip(face,uv)))
    return {f"{part}.obj": "\n".join(lines)+"\n",
            f"{part}.mtl": f"newmtl Shell\nKd 1 1 1\nmap_Kd {part}.png\n", f"{part}.png": png}


def preview_uv(folder, part):
    points, faces = generate.load_stl(folder/f"{part}.stl")
    profile = json.loads((folder/"profile.json").read_text())
    result = bytearray()
    for wrap in (False, True):
        coords, mapped = surface.layout(points, faces, profile, part, wrap)
        for face, outer in zip(faces,mapped):
            for i in face:
                u,v = coords[i] if outer else (.02,.98)
                result.extend(struct.pack("<ff",u,1-v))
    return bytes(result)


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
        part, wrap = payload.get("part","top"), payload.get("wrap",True)
        if part not in ("top","base") or type(wrap) is not bool:
            raise ValueError("Invalid artwork part or coverage.")
        if kind == "fullspectrum":
            if not fullspectrum.available():
                raise ValueError("FullSpectrum is unavailable. Use the Docker build or export OBJ.")
            return fullspectrum.project(folder, payload.get("material"), payload.get("colors"),
                                        *artwork_pixels(payload.get("artwork")), part, wrap)
        if kind == "artwork":
            files = artwork_files(folder, payload.get("artwork"), part, wrap)
            stream = io.BytesIO()
            with ZipFile(stream, "w", ZIP_DEFLATED) as z:
                for name, content in files.items():
                    z.writestr(name, content)
            return f"FM1-FullSpectrum-{part}.zip", stream.getvalue()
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
                                  fullspectrum=fullspectrum.available(), materials=projects.MATERIALS))
        uv = re.fullmatch(r"/models/(default|[a-f0-9]{24})/(top|base)\.uv", path)
        if uv:
            studio = self.server.studio
            folder = studio.default if uv[1] == "default" else studio.work/uv[1]
            if (folder/"profile.json").is_file():
                return self.send(preview_uv(folder,uv[2]), uv[2]+".uv")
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
            limit = 13*1024*1024 if self.path == "/api/download" else 32768
            if not 0 < length <= limit:
                raise ValueError("Request exceeds the upload limit.")
            payload = json.loads(self.rfile.read(length))
            if length > 32768 and (not isinstance(payload, dict) or payload.get("format") not in ("artwork","fullspectrum")
                                   or len(json.dumps(payload.get("profile", {}))) > 32768):
                raise ValueError("Send a profile of up to 32 KiB.")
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
