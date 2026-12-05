"""UYAP Doküman Editörü (.udf) yazıcısı — yalnız standart kütüphane.

UDF bir ZIP'tir; içindeki content.xml şu sıradadır (gerçek UYAP dosyalarından çıkarıldı):
    <template format_id="1.8">
      <content><![CDATA[tüm metin; paragraflar \n ile biter]]></content>
      <properties><pageFormat .../></properties>
      <elements resolver="hvl-default"><paragraph ...><content startOffset length .../></paragraph>...</elements>
      <styles><style name="default" .../><style name="hvl-default" .../></styles>
    </template>
Ofsetler Java dizesi gibi UTF-16 kod birimiyle sayılır. Ölçüler punto. LineSpacing satır
yüksekliğine eklenen paydır (0.0 tek satır, 0.5 = 1,5 satır).
E-imza (sign.sgn) ve UYAP meta verisi (documentproperties.xml) üretilmez; imza UYAP
editöründe atılır.
"""
from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import quoteattr

from . import model
from .model import Belge

FORMAT_ID = "1.8"
# Sayfa numarası: gerçek UYAP dosyalarındaki <footer> öğesi (elements'in son çocuğu). Numara
# pageNumber-* özellikleriyle çizilir; altbilgi paragrafı metnin sonundaki boş satıra bağlanır.
SAYFA_NO_KODU = "BSP32_40"     # UYAP 5.4.21'de denendi: alt ortada yalnız sayfa no ("2"); 2120 = sağda "2/2"
_GECERSIZ = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f￾￿]")


def _u16(metin: str) -> int:
    return len(metin.encode("utf-16-le")) // 2


def _sayi(deger: float) -> str:
    return repr(round(float(deger), 3))


def _oz(**ozellikler) -> str:
    return "".join(f" {k}={quoteattr(str(v))}" for k, v in ozellikler.items() if v is not None)


def _cdata(metin: str) -> str:
    return "<![CDATA[" + metin.replace("]]>", "]]]]><![CDATA[>") + "]]>"


def content_xml(belge: Belge, sayfa_no: bool = True, sayfa_no_kodu: str = SAYFA_NO_KODU) -> str:
    metin_parcalari: list[str] = []
    paragraf_xml: list[str] = []
    ofset = 0
    satir_payi = model.SATIR_ARALIGI - 1.0

    for p in belge.paragraflar:
        runs = []
        parcalar = [pc for pc in p.parcalar if pc.metin] or [model.Parca("")]
        for i, pc in enumerate(parcalar):
            yazi = _GECERSIZ.sub("", pc.metin.replace("\n", " "))
            if i == len(parcalar) - 1:
                yazi += "\n"               # paragrafın son parçası kendi satır sonunu taşır
            if not yazi:
                continue
            uzunluk = _u16(yazi)
            runs.append("<content" + _oz(
                family=model.YAZI_TIPI, size=p.punto,
                bold="true" if pc.kalin else None, italic="true" if pc.italik else None,
                startOffset=ofset, length=uzunluk) + " />")
            metin_parcalari.append(yazi)
            ofset += uzunluk
        # UYAP editörü (Swing ParagraphView) sekme konumlarını LeftIndent'ten ölçer. Asılı girintili
        # etikette ":" sekmesi bu yüzden negatif olur; böylece taşan satır değer sütunundan sürer.
        sol, ilk = p.sol_girinti, p.ilk_satir
        sekme = ",".join(f"{_sayi((s - sol) or 0.1)}:0:0" for s in p.sekmeler) or None
        paragraf_xml.append("<paragraph" + _oz(
            Alignment=p.hizalama, LineSpacing=_sayi(satir_payi),
            LeftIndent=_sayi(sol), RightIndent=_sayi(p.sag_girinti),
            FirstLineIndent=_sayi(ilk), SpaceAbove=_sayi(p.once), SpaceBelow=_sayi(p.sonra),
            TabSet=sekme) + ">" + "".join(runs) + "</paragraph>")

    if sayfa_no:
        altbilgi_ofset = ofset
        metin_parcalari.append("\n")
        ofset += 1
        paragraf_xml.append(
            "<footer" + _oz(**{
                "background": "-1", "foreground": "-8355712", "pageNumber-color": "-16777216",
                "pageNumber-fontBold": "false", "pageNumber-fontFace": model.YAZI_TIPI,
                "pageNumber-fontItalic": "false", "pageNumber-fontSize": "11",
                "pageNumber-foreStr": "", "pageNumber-spec": sayfa_no_kodu}) + ">"
            + "<paragraph" + _oz(Alignment=model.ORTA, LineSpacing="0.0", LeftIndent="0.0", RightIndent="0.0",
                                 SpaceAbove="0.0", SpaceBelow="0.0", description="Gövde",
                                 family=model.YAZI_TIPI, resolver="default", size=model.PUNTO) + ">"
            + "<content" + _oz(family=model.YAZI_TIPI, resolver="default", size=model.PUNTO,
                               startOffset=altbilgi_ofset, length=1) + " />"
            + "</paragraph></footer>")

    tum_metin = "".join(metin_parcalari)
    sayfa = "<pageFormat" + _oz(
        mediaSizeName="1", leftMargin=_sayi(model.KENAR_SOL), rightMargin=_sayi(model.KENAR_SAG),
        topMargin=_sayi(model.KENAR_UST), bottomMargin=_sayi(model.KENAR_ALT),
        paperOrientation="1", headerFOffset="20.0", footerFOffset="20.0") + " />"
    stiller = (
        '<style name="default" description="Geçerli" family="Dialog" size="12" bold="false" '
        'italic="false" foreground="-13421773" FONT_ATTRIBUTE_KEY="javax.swing.plaf.FontUIResource'
        '[family=Dialog,name=Dialog,style=plain,size=12]" />'
        f'<style name="hvl-default" family={quoteattr(model.YAZI_TIPI)} size="{model.PUNTO}" description="Gövde" />'
    )
    return (
        '<?xml version="1.0" encoding="UTF-8" ?>\n\n'
        f'<template format_id="{FORMAT_ID}" >\n'
        f"<content>{_cdata(tum_metin)}</content>\n"
        f"<properties>{sayfa}</properties>\n"
        '<elements resolver="hvl-default" >\n' + "\n".join(paragraf_xml) + "\n</elements>\n"
        f"<styles>{stiller}</styles>\n"
        "</template>\n"
    )


def yaz(belge: Belge, yol: Path) -> Path:
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(yol, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("content.xml", content_xml(belge).encode("utf-8"))
    return yol
