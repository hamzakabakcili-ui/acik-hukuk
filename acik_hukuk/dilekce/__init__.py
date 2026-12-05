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


def _bos_ad(taban: Path, uzantilar: list[str]) -> Path:
    """Var olan dosyanın üzerine yazmamak için "ad", "ad-2", "ad-3" … içinden ilk boş olanı seçer."""
    aday, n = taban, 1
    while any(aday.with_name(aday.name + u).exists() for u in uzantilar):
        n += 1
        aday = taban.with_name(f"{taban.name}-{n}")
    return aday


def kaydet(metin: str, dosya_yolu: str | None = None, bicim: str = "ikisi",
           uzerine_yaz: bool = False) -> dict:
    """Metni Tekin biçimiyle (.udf ve/veya .docx) kaydeder; yazılan dosyaların tam yolunu döndürür.

    Aynı adlı dosya varsa üzerine yazılmaz, "-2", "-3" eki verilir (avukat UYAP'ta gerçek bilgileri
    eklemiş olabilir); `uzerine_yaz=True` bunu kapatır.
    """
    bicim = (bicim or "ikisi").strip().lower()
    if bicim not in BICIMLER:
        raise ValueError(f"bicim şunlardan biri olmalı: {', '.join(BICIMLER)}")
    if not metin or not metin.strip():
        raise ValueError("metin boş")

    if dosya_yolu:
        yol = Path(dosya_yolu).expanduser()
        if not yol.is_absolute():
            yol = varsayilan_klasor() / yol
        if yol.is_dir():
            yol = yol / "dilekce"
    else:
        yol = varsayilan_klasor() / "dilekce"
    ad = yol.name
    if Path(ad).suffix.lower() in (".udf", ".docx", ".md", ".txt"):
        ad = ad[: -len(Path(ad).suffix)]   # yalnız bilinen uzantı atılır ("… 05.12.2026" korunur)
    yol = yol.with_name(_guvenli_ad(ad))

    uzantilar = [u for b, u in (("udf", ".udf"), ("docx", ".docx")) if bicim in (b, "ikisi")]
    if not uzerine_yaz:
        yol = _bos_ad(yol, uzantilar)

    belge = ayristir(metin)
    yazilan = []
    for u in uzantilar:
        hedef = yol.with_name(yol.name + u)
        yazici = udf if u == ".udf" else docx
        yazilan.append(str(yazici.yaz(belge, hedef).resolve()))
    return {
        "dosyalar": yazilan,
        "paragraf_sayisi": len(belge.paragraflar),
        "bicim": "Times New Roman 12 (başlık 14), 1,5 satır, kenarlar 2,5 cm / sol 3,5 cm, iki yana yaslı",
        "not": "UDF, UYAP Doküman Editörü'nde açılıp e-imzayla imzalanmalıdır; imza bu araçla atılmaz. "
               "Aynı adlı dosya varsa üzerine yazılmadı, yeni ad verildi.",
    }


__all__ = ["ayristir", "denetle", "kaydet", "BICIMLER"]
