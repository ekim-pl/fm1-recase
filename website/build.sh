#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "$0")/.."
template_dir=${1:-.ekim-pages}
output_dir=${2:-build/pages}

python3 "$template_dir/scripts/build_site.py" --out "$output_dir"
mkdir -p "$output_dir/assets/downloads" "$output_dir/assets/views"
cp export/{FM1.3mf,FM1.svg,profile.json,top.stl,base.stl,ports.stl,foot.stl} "$output_dir/assets/downloads/"
cp views/{front,inside,parts,rear,under}.png "$output_dir/assets/views/"
