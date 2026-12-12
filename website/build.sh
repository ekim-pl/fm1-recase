#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "$0")/.."
template_dir=${1:-.ekim-pages}
output_dir=${2:-build/pages}

PYTHONPATH="$template_dir/scripts" python3 - "$output_dir" <<'PY'
import sys
from os.path import relpath
from pathlib import Path

from build_site import MD, build

output = Path(sys.argv[1])
# The home and gallery pages use layout markup from this repository.
MD.options["html"] = True
MD.enable(["html_block", "html_inline"])
build(Path("website"), output)

for page in output.rglob("*.html"):
    html = page.read_text(encoding="utf-8")
    stylesheet = Path(relpath(output / "assets/layout.css", page.parent)).as_posix()
    page.write_text(
        html.replace("</head>", f'  <link rel="stylesheet" href="{stylesheet}">\n</head>', 1),
        encoding="utf-8",
    )
PY
mkdir -p "$output_dir/assets/downloads" "$output_dir/assets/views"
cp export/{FM1.3mf,FM1.svg,profile.json,top.stl,base.stl,ports.stl,foot.stl} "$output_dir/assets/downloads/"
cp views/{front,inside,parts,rear,under}.png "$output_dir/assets/views/"
