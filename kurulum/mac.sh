#!/bin/bash
# acik-hukuk kurulumu (macOS / Linux). Terminale tek satır:
#   Tek satır:  curl -LsSf https://raw.githubusercontent.com/hamzakabakcili-ui/acik-hukuk/main/kurulum/mac.sh | bash
#   Zip'ten:    klasördeki 'Mac-Kur.command' dosyasına sağ tık → Aç
set -euo pipefail
# Kaynak: 1) ACIK_HUKUK_KAYNAK  2) betiğin bulunduğu açılmış zip klasörü  3) GitHub (git gerekmez)
BURASI="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
if [ -n "${ACIK_HUKUK_KAYNAK:-}" ]; then
  KAYNAK="$ACIK_HUKUK_KAYNAK"
elif [ -n "$BURASI" ] && [ -f "$BURASI/../pyproject.toml" ]; then
  KAYNAK="$(cd "$BURASI/.." && pwd)"
else
  KAYNAK="https://github.com/hamzakabakcili-ui/acik-hukuk/archive/refs/heads/main.zip"
fi

echo "== acik-hukuk kurulumu =="
export PATH="$HOME/.local/bin:$PATH"
if ! command -v uv >/dev/null 2>&1; then
  echo "-> uv (Python araç yöneticisi) kuruluyor..."
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi

echo "-> acik-hukuk kuruluyor/güncelleniyor ($KAYNAK)..."
uv tool install --force --reinstall --python 3.12 "$KAYNAK"

echo "-> Codex ayarlanıyor..."
"$(uv tool dir --bin)/acik-hukuk" kur
echo
"$(uv tool dir --bin)/acik-hukuk" dene || echo "(Erişim denemesi başarısız; internet bağlantınızı kontrol edin.)"
