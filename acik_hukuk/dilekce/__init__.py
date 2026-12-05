"""Dilekçe modülü: sade işaretlemeli metni denetler ve UDF (UYAP) / DOCX olarak kaydeder."""
from __future__ import annotations

import re
from pathlib import Path

from . import docx, udf
from .denetim import denetle
from .model import ayristir

BICIMLER = ("udf", "docx", "ikisi")


def varsayilan_klasor() -> Path:
    belgeler = Path.home() / "Documents"
    return (belgeler if belgeler.is_dir() else Path.home()) / "Dilekceler"


def _guvenli_ad(ad: str) -> str:
    ad = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", ad).strip(" .")
    return ad or "dilekce"


def kaydet(metin: str, dosya_yolu: str | None = None, bicim: str = "ikisi") -> dict:
    """Metni Tekin biçimiyle (.udf ve/veya .docx) kaydeder; yazılan dosyaların tam yolunu döndürür."""
    bicim = (bicim or "ikisi").strip().lower()
    if bicim not in BICIMLER:
        raise ValueError(f"bicim şunlardan biri olmalı: {', '.join(BICIMLER)}")
    if not metin or not metin.strip():
        raise ValueError("metin boş")

    if dosya_yolu:
        yol = Path(dosya_yolu).expanduser()
        if not yol.is_absolute():
            yol = varsayilan_klasor() / yol
    else:
        yol = varsayilan_klasor() / "dilekce"
    if yol.suffix.lower() in (".udf", ".docx", ".md", ".txt"):
        yol = yol.with_suffix("")
    yol = yol.with_name(_guvenli_ad(yol.name))

    belge = ayristir(metin)
    yazilan = []
    if bicim in ("udf", "ikisi"):
        yazilan.append(str(udf.yaz(belge, yol.with_suffix(".udf")).resolve()))
    if bicim in ("docx", "ikisi"):
        yazilan.append(str(docx.yaz(belge, yol.with_suffix(".docx")).resolve()))
    return {
        "dosyalar": yazilan,
        "paragraf_sayisi": len(belge.paragraflar),
        "bicim": "Times New Roman 12 (başlık 14), 1,5 satır, kenarlar 2,5 cm / sol 3,5 cm, iki yana yaslı",
        "not": "UDF, UYAP Doküman Editörü'nde açılıp e-imzayla imzalanmalıdır; imza bu araçla atılmaz.",
    }


__all__ = ["ayristir", "denetle", "kaydet", "BICIMLER"]
