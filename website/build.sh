#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "$0")/.."
template_dir=${1:-.ekim-pages}
output_dir=${2:-build/pages}

PYTHONPATH="$template_dir/scripts" python3 - "$output_dir" <<'PY'
import re
import sys
from pathlib import Path

from build_site import MD, build

output = Path(sys.argv[1])
# The home and gallery pages use layout markup from this repository.
MD.options["html"] = True
MD.enable(["html_block", "html_inline"])
build(Path("website"), output)

globe_script = "https://cdn.gtranslate.net/widgets/latest/globe.js"
language_switch = (
    '    <nav class="languages" aria-label="Choose language">\n'
    '      <div class="gtranslate_wrapper notranslate" translate="no" data-preferred=""></div>\n'
    '      <span class="translation-help">Use your browser’s Translate option</span>\n'
    '    </nav>\n'
)

for page in output.glob("*.html"):
    html = page.read_text(encoding="utf-8")
    head = (
        f'  <link rel="canonical" href="{page.name}">\n'
        '  <link rel="stylesheet" href="assets/layout.css">\n'
        '  <script defer src="assets/translate.js"></script>\n'
        f'  <script defer src="{globe_script}"></script>\n'
        '</head>'
    )
    html = html.replace("</head>", head, 1)
    html = html.replace('    <a class="repo"', language_switch + '    <a class="repo"', 1)
    html = html.replace('class="brand"', 'class="brand" translate="no"', 1)
    html = html.replace('class="signature"', 'class="signature" translate="no"', 1)
    html = re.sub(
        r'<(pre|code)( class="[^"]+")?>',
        lambda tag: f'<{tag[1]} translate="no"{tag[2] or ""}>',
        html,
    )
    page.write_text(html, encoding="utf-8")

    # Existing /pl/ links serve the English original and request Polish.
    legacy = output / "pl" / page.name
    legacy.parent.mkdir(exist_ok=True)
    legacy_html = re.sub(
        r'\b(href|src)="(?![a-zA-Z][a-zA-Z0-9+.-]*:|[/#])([^"]+)"',
        r'\1="../\2"',
        html,
    )
    legacy.write_text(
        legacy_html.replace('data-preferred=""', 'data-preferred="pl"', 1),
        encoding="utf-8",
    )
PY
mkdir -p "$output_dir/assets/downloads" "$output_dir/assets/views"
cp export/{FM1.3mf,FM1.svg,profile.json,top.stl,base.stl,ports.stl,foot.stl} "$output_dir/assets/downloads/"
cp views/{front,inside,parts,rear,under}.png "$output_dir/assets/views/"
