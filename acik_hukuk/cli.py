"""Komut satırı: acik-hukuk sunucu | kur | kaldir | dene | surum"""
from __future__ import annotations

import sys

from . import __version__

YARDIM = """acik-hukuk {v}

  acik-hukuk kur      Codex ayarını yazar ve skill'leri kopyalar
  acik-hukuk kaldir   Codex ayarını ve skill'leri kaldırır
  acik-hukuk dene     Resmî kaynaklara erişimi sınar
  acik-hukuk sunucu   MCP sunucusunu başlatır (Codex bunu kendisi çağırır)
"""


def dene() -> int:
    from turk_hukuku_ictihat import yargitay
    from turk_hukuku_mevzuat import mevzuat

    hata = 0
    try:
        m = mevzuat.madde("TBK", 344)
        print("✓ Mevzuat:", (m.get("metin") or "")[:80].replace("\n", " "), "…")
    except Exception as e:  # noqa: BLE001
        hata = 1
        print("✗ Mevzuat erişilemedi:", e)
    try:
        s = yargitay.ara("kira tespit hakkaniyet", adet=2)
        ilk = (s.get("sonuclar") or [{}])[0]
        print("✓ Yargıtay:", ilk.get("atif", "sonuç yok"))
    except Exception as e:  # noqa: BLE001
        hata = 1
        print("✗ Yargıtay erişilemedi:", e)
    return hata


def main() -> None:
    komut = sys.argv[1] if len(sys.argv) > 1 else ""
    if komut == "sunucu":
        from .server import calistir
        calistir()
    elif komut == "kur":
        from .kurulum import kur
        kur()
    elif komut == "kaldir":
        from .kurulum import kaldir
        kaldir()
    elif komut == "dene":
        sys.exit(dene())
    elif komut in ("surum", "--version"):
        print(__version__)
    else:
        print(YARDIM.format(v=__version__))
