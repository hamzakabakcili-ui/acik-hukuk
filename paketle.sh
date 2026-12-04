#!/bin/bash
# Arkadaşa gönderilecek zip'i üretir: dist/acik-hukuk-<sürüm>.zip (son commit'ten)
set -euo pipefail
cd "$(dirname "$0")"
SURUM=$(python3 -c "import tomllib;print(tomllib.load(open('pyproject.toml','rb'))['project']['version'])")
mkdir -p dist
git archive --format=zip --prefix="acik-hukuk-$SURUM/" -o "dist/acik-hukuk-$SURUM.zip" HEAD
echo "Hazır: dist/acik-hukuk-$SURUM.zip"
