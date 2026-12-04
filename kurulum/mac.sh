#!/bin/bash
# acik-hukuk kurulumu (macOS / Linux). Terminale tek satır:
#   curl -LsSf https://raw.githubusercontent.com/hamzakabakcili-ui/acik-hukuk/main/kurulum/mac.sh | bash
set -euo pipefail
KAYNAK="${ACIK_HUKUK_KAYNAK:-git+https://github.com/hamzakabakcili-ui/acik-hukuk}"

echo "== acik-hukuk kurulumu =="
export PATH="$HOME/.local/bin:$PATH"
if ! command -v uv >/dev/null 2>&1; then
  echo "-> uv (Python araç yöneticisi) kuruluyor..."
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi

echo "-> acik-hukuk indiriliyor/güncelleniyor..."
uv tool install --force --python 3.12 "$KAYNAK"

echo "-> Codex ayarlanıyor..."
"$(uv tool dir --bin)/acik-hukuk" kur
echo
"$(uv tool dir --bin)/acik-hukuk" dene || echo "(Erişim denemesi başarısız; internet bağlantınızı kontrol edin.)"
