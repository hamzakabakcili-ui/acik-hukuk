"""Komut satırı: acik-hukuk sunucu | kur | kaldir | dene | surum"""
from __future__ import annotations

import sys

from . import __version__

YARDIM = """acik-hukuk {v}

  acik-hukuk kur      Codex ayarını yazar ve skill'leri kopyalar
  acik-hukuk kaldir   Codex ayarını ve skill'leri kaldırır
  acik-hukuk durum    Kurulumu denetler (ayar dosyası, komut yolu, skill'ler)
  acik-hukuk dene     Resmî kaynaklara erişimi sınar
  acik-hukuk sunucu   MCP sunucusunu başlatır (Codex bunu kendisi çağırır)
"""


def dene() -> int:
    from turk_hukuku_mevzuat import mevzuat

    from . import bedesten

    hata = 0
    denemeler = [
        ("Mevzuat", lambda: (mevzuat.madde("TBK", 344).get("metin") or "")[:70].replace("\n", " ") + " …"),
        ("Yargıtay", lambda: bedesten.ara("kira tespit hakkaniyet", "yargitay", adet=1)["sonuclar"][0]["atif"]),
        ("Danıştay", lambda: bedesten.ara("imar para cezası", "danistay", adet=1)["sonuclar"][0]["atif"]),
        ("Bölge Adliye", lambda: bedesten.ara("kira tespit", "bam", adet=1)["sonuclar"][0]["atif"]),
    ]
    for ad, f in denemeler:
        try:
            print(f"✓ {ad}: {f()}")
        except Exception as e:  # noqa: BLE001
            hata = 1
            print(f"✗ {ad} erişilemedi: {e}")
    return hata


def _cikti_utf8() -> None:
    """Windows'ta çıktı yönlendirilince (cp1252/cp1254) '✓' gibi karakterler çökme yaratır."""
    for akis in (sys.stdout, sys.stderr):
        try:
            akis.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main() -> None:
    komut = sys.argv[1] if len(sys.argv) > 1 else ""
    if komut != "sunucu":  # MCP stdio akışına dokunma
        _cikti_utf8()
    if komut == "sunucu":
        from .server import calistir
        calistir()
    elif komut == "kur":
        from .kurulum import kur
        kur()
    elif komut == "kaldir":
        from .kurulum import kaldir
        kaldir()
    elif komut == "durum":
        from .kurulum import durum
        sys.exit(durum())
    elif komut == "dene":
        sys.exit(dene())
    elif komut in ("surum", "--version"):
        print(__version__)
    else:
        print(YARDIM.format(v=__version__))
