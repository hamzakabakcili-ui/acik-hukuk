"""Word (.docx) yazıcısı — yalnız standart kütüphane (python-docx bağımlılığı yok).

Üretilen paket en küçük geçerli WordprocessingML'dir: [Content_Types].xml, _rels/.rels,
word/document.xml, word/styles.xml, word/_rels/document.xml.rels, docProps/core.xml.
Ölçüler twip (1/20 punto) ve yarım punto cinsindendir.
"""
from __future__ import annotations

import re
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

from . import model
from .model import Belge

_GECERSIZ = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f￾￿]")
_HIZA = {model.SOL: "left", model.ORTA: "center", model.SAG: "right", model.IKI_YANA: "both"}


def _twip(punto: float) -> int:
    return int(round(punto * 20))


def _run(metin: str, kalin: bool, italik: bool, punto: int) -> str:
    ozellik = (f'<w:rFonts w:ascii="{model.YAZI_TIPI}" w:hAnsi="{model.YAZI_TIPI}" '
               f'w:cs="{model.YAZI_TIPI}" w:eastAsia="{model.YAZI_TIPI}"/>'
               + ("<w:b/><w:bCs/>" if kalin else "") + ("<w:i/><w:iCs/>" if italik else "")
               + f'<w:sz w:val="{punto * 2}"/><w:szCs w:val="{punto * 2}"/>')
    govde = []
    for i, parca in enumerate(_GECERSIZ.sub("", metin).split("\t")):
        if i:
            govde.append("<w:tab/>")
        if parca:
            govde.append(f'<w:t xml:space="preserve">{escape(parca)}</w:t>')
    return f"<w:r><w:rPr>{ozellik}</w:rPr>{''.join(govde)}</w:r>"


def _paragraf(p: model.Paragraf) -> str:
    ppr = [f'<w:spacing w:before="{_twip(p.once)}" w:after="{_twip(p.sonra)}" '
           f'w:line="{int(240 * model.SATIR_ARALIGI)}" w:lineRule="auto"/>']
    if p.sekmeler:
        ppr.insert(0, "<w:tabs>" + "".join(
            f'<w:tab w:val="left" w:pos="{_twip(s)}"/>' for s in p.sekmeler) + "</w:tabs>")
    girinti = f'w:left="{_twip(p.sol_girinti)}" w:right="{_twip(p.sag_girinti)}"'
    if p.ilk_satir < 0:
        girinti += f' w:hanging="{_twip(-p.ilk_satir)}"'
    elif p.ilk_satir > 0:
        girinti += f' w:firstLine="{_twip(p.ilk_satir)}"'
    ppr.append(f"<w:ind {girinti}/>")
    ppr.append(f'<w:jc w:val="{_HIZA[p.hizalama]}"/>')
    runs = "".join(_run(pc.metin, pc.kalin, pc.italik, p.punto) for pc in p.parcalar if pc.metin)
    return f"<w:p><w:pPr>{''.join(ppr)}</w:pPr>{runs}</w:p>"


def document_xml(belge: Belge) -> str:
    govde = "".join(_paragraf(p) for p in belge.paragraflar)
    bolum = (
        '<w:sectPr><w:footerReference w:type="default" r:id="rId2"/><w:pgSz w:w="11906" w:h="16838"/>'
        f'<w:pgMar w:top="{_twip(model.KENAR_UST)}" w:right="{_twip(model.KENAR_SAG)}" '
        f'w:bottom="{_twip(model.KENAR_ALT)}" w:left="{_twip(model.KENAR_SOL)}" '
        'w:header="708" w:footer="708" w:gutter="0"/></w:sectPr>'
    )
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            f"<w:body>{govde}{bolum}</w:body></w:document>")


_STILLER = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
    '<w:docDefaults><w:rPrDefault><w:rPr>'
    f'<w:rFonts w:ascii="{model.YAZI_TIPI}" w:hAnsi="{model.YAZI_TIPI}" w:cs="{model.YAZI_TIPI}" '
    f'w:eastAsia="{model.YAZI_TIPI}"/><w:sz w:val="{model.PUNTO * 2}"/>'
    f'<w:szCs w:val="{model.PUNTO * 2}"/><w:lang w:val="tr-TR"/>'
    '</w:rPr></w:rPrDefault><w:pPrDefault><w:pPr>'
    f'<w:spacing w:after="0" w:line="{int(240 * model.SATIR_ARALIGI)}" w:lineRule="auto"/>'
    '</w:pPr></w:pPrDefault></w:docDefaults>'
    '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>'
    '</w:styles>'
)
_TURLER = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
    '<Override PartName="/word/styles.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
    '<Override PartName="/word/footer1.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
    '<Override PartName="/docProps/core.xml" '
    'ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
    '</Types>'
)
_KOK_ILISKI = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
    'relationships/officeDocument" Target="word/document.xml"/>'
    '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/'
    'relationships/metadata/core-properties" Target="docProps/core.xml"/>'
    '</Relationships>'
)
_BELGE_ILISKI = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
    'relationships/styles" Target="styles.xml"/>'
    '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
    'relationships/footer" Target="footer1.xml"/>'
    '</Relationships>'
)


_ALTBILGI = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
    '<w:p><w:pPr><w:jc w:val="center"/></w:pPr>'
    '<w:r><w:rPr><w:sz w:val="22"/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>'
    '<w:r><w:rPr><w:sz w:val="22"/></w:rPr><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
    '<w:r><w:rPr><w:sz w:val="22"/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r>'
    '<w:r><w:rPr><w:sz w:val="22"/></w:rPr><w:t>1</w:t></w:r>'
    '<w:r><w:rPr><w:sz w:val="22"/></w:rPr><w:fldChar w:fldCharType="end"/></w:r>'
    '</w:p></w:ftr>'
)


def _cekirdek() -> str:
    zaman = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            '<dc:title>Dilekçe</dc:title><dc:language>tr-TR</dc:language>'
            f'<dcterms:created xsi:type="dcterms:W3CDTF">{zaman}</dcterms:created>'
            '</cp:coreProperties>')


def yaz(belge: Belge, yol: Path) -> Path:
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(yol, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", _TURLER)
        z.writestr("_rels/.rels", _KOK_ILISKI)
        z.writestr("word/document.xml", document_xml(belge))
        z.writestr("word/styles.xml", _STILLER)
        z.writestr("word/_rels/document.xml.rels", _BELGE_ILISKI)
        z.writestr("word/footer1.xml", _ALTBILGI)
        z.writestr("docProps/core.xml", _cekirdek())
    return yol
