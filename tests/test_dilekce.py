"""Dilekçe modülü: denetleyici kuralları, ayrıştırıcı, UDF ve DOCX yazıcıları (ağ gerektirmez)."""
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from acik_hukuk import dilekce, kurulum
from acik_hukuk.dilekce import docx, model, udf

ORNEKLER = Path(__file__).parent / "ornekler"
ALTIN = (ORNEKLER / "zina-bosanma.md").read_text(encoding="utf-8")
TURLER = Path(kurulum.__file__).parent / "skills" / "dilekce-taslak" / "references" / "turler"


def kurallar(metin, tur="dava"):
    return {(b["kural"], b["seviye"]) for b in dilekce.denetle(metin, tur)["bulgular"]}


# --- Denetleyici -----------------------------------------------------------------------

def test_altin_ornek_temiz():
    r = dilekce.denetle(ALTIN, "dava")
    assert r["gecti"] is True
    assert r["ozet"]["hata"] == 0 and r["ozet"]["uyari"] == 0
    assert {"makam", "davaci", "davali", "konu", "aciklamalar", "deliller", "dayanak", "sonuc",
            "imza"} <= set(r["ozet"]["bolumler"])


@pytest.mark.parametrize("dosya,tur", [("zina-bosanma.md", "dava"), ("kira-cevap.md", "cevap"),
                                      ("tapu-iptal-romen.md", "dava")])
def test_altin_ornekler(dosya, tur):
    r = dilekce.denetle((ORNEKLER / dosya).read_text(encoding="utf-8"), tur)
    assert (r["ozet"]["hata"], r["ozet"]["uyari"]) == (0, 0), r["bulgular"]


def test_ederiz_tum_metinde():
    metin = ALTIN.replace("Komşu B bu konuda tanıklık etmeye hazırdır.",
                          "Komşu B'nin dinlenmesini talep ederiz.")
    assert ("SONUC-EDERIZ", "uyari") in kurallar(metin)


BOZUK = [
    # (eski, yeni, tür, kural, seviye)
    ("# İSTANBUL ASLİYE HUKUK MAHKEMESİNE", "# İSTANBUL ASLİYE HUKUK MAHKEMESİ SAYIN HAKİMLİĞİNE",
     "dava", "MAKAM-SAYIN", "uyari"),
    ("# İSTANBUL ASLİYE HUKUK MAHKEMESİNE", "# İSTANBUL NÖBETÇİ ASLİYE HUKUK MAHKEMESİNE",
     "dava", "MAKAM-NOBETCI", "uyari"),
    ("# İSTANBUL ASLİYE HUKUK MAHKEMESİNE", "# İSTANBUL ASLİYE HUKUK MAHKEMESİ HAKİMLİĞİNE",
     "dava", "MAKAM-HAKIMLIK", "uyari"),
    ("# İSTANBUL ASLİYE HUKUK MAHKEMESİNE", "# İSTANBUL ASLİYE HUKUK MAHKEMESİ'NE",
     "dava", "MAKAM-KESME", "uyari"),
    ("# İSTANBUL ASLİYE HUKUK MAHKEMESİNE", "# YARGITAY 2. HUKUK DAİRESİ BAŞKANLIĞINA",
     "dava", "MAKAM-DAIRE", "uyari"),
    ("# İSTANBUL ASLİYE HUKUK MAHKEMESİNE", "# İSTANBUL İDARE MAHKEMESİ HAKİMİNE",
     "idari_dava", "MAKAM-IDARI", "uyari"),
    ("DAVACI          :", "CEVABA CEVAP VEREN DAVACI :", "dava", "TARAF-SIFAT", "uyari"),
    ("DAVANIN KONUSU  : Zina sebebiyle boşanma davasıdır.",
     "DAVANIN KONUSU  : " + "Davalının uzun süredir devam eden sadakatsizliği ve evlilik birliğini sarsan "
     "davranışları nedeniyle, müvekkilin uğradığı zararlar ve tüm koşullar birlikte değerlendirildiğinde, "
     "tarafların boşanmalarına ve müvekkil lehine maddi ve manevi tazminata karar verilmesi talebiyle "
     "açılan zina sebebiyle boşanma davasıdır ve davalının kusuru açıktır.",
     "dava", "KONU-UZUN", "uyari"),
    ("DAVANIN KONUSU  : Zina sebebiyle boşanma davasıdır.", "DAVANIN KONUSU  : İptal davasıdır.",
     "idari_dava", "KONU-IDARI", "uyari"),
    ("HUKUKİ SEBEPLER : TMK m.161/1, HMK m.119", "HUKUKİ SEBEPLER : TMK, HMK ve ilgili mevzuat",
     "dava", "DAYANAK-ADSIZ", "uyari"),
    ("boşanmalarına karar verilmesini vekil olarak talep ederim.",
     "boşanmalarına karar verilmesini, zira davalı açıkça haksızdır, vekil olarak talep ederim.",
     "dava", "SONUC-GEREKCE", "uyari"),
    ("vekil olarak talep ederim.", "talep ederiz.", "dava", "SONUC-EDERIZ", "uyari"),
    ("vekil olarak talep ederim.", "saygılarımızla arz ve talep ederiz.", "dava", "SONUC-ARZ", "uyari"),
    ("vekil olarak talep ederim.", "rica ederim.", "dava", "SONUC-RICA", "uyari"),
    ("Komşu B bu konuda tanıklık etmeye hazırdır.",
     "Davacının bizden başka bir talebi yoktur.", "dava", "KISISEL-ZAMIR", "uyari"),
    ("Komşu B bu konuda tanıklık etmeye hazırdır.",
     "Bu durum bize de bildirilmiştir.", "dava", "KISISEL-ZAMIR", "uyari"),
    ("Komşu B bu konuda tanıklık etmeye hazırdır.",
     "Davalı vekili açıkça yalan söylemektedir.", "dava", "VEKIL-SALDIRI", "hata"),
    ("Komşu B bu konuda tanıklık etmeye hazırdır.",
     "Davalı ayyaşın tekidir.", "dava", "TCK128", "uyari"),
    (">> Av. [VEKİL AD SOYAD]", ">> AV. [VEKİL AD SOYAD]", "dava", "UNVAN", "uyari"),
    ("Komşu B bu konuda tanıklık etmeye hazırdır.",
     "Yargıtay'ın yerleşik içtihatları da bu yöndedir.", "dava", "KAYNAKSIZ-ICTIHAT", "hata"),
    ("Komşu B bu konuda tanıklık etmeye hazırdır.",
     "Yargıtay 2. HD, E. 2020/1234 sayılı kararı da aynı yöndedir.", "dava", "KUNYE-BICIM", "uyari"),
    ("Komşu B bu konuda tanıklık etmeye hazırdır.",
     "DAVALI KOCA EVLİLİK BİRLİĞİNİ AĞIR ŞEKİLDE SARSMIŞTIR VE BU DURUM KESİNDİR.",
     "dava", "VURGU-BUYUK-HARF", "uyari"),
    ("Komşu B bu konuda tanıklık etmeye hazırdır.",
     "Komşu B bu konuda tanıklık etmeye hazır olmuş değildir.", "dava", "GEREKSIZ-KELIME", "uyari"),
]


@pytest.mark.parametrize("eski,yeni,tur,kural,seviye", BOZUK, ids=[b[3] + "-" + b[4] for b in BOZUK])
def test_kural_yakalanir(eski, yeni, tur, kural, seviye):
    assert eski in ALTIN
    assert (kural, seviye) in kurallar(ALTIN.replace(eski, yeni, 1), tur)


def test_bolum_eksik():
    metin = re.sub(r"\nDELİLLER.*?(?=HUKUKİ SEBEPLER)", "\n", ALTIN, flags=re.S)
    r = dilekce.denetle(metin, "dava")
    assert r["gecti"] is False
    assert any(b["kural"] == "BOLUM-EKSIK" and "DELİLLER" in b["alinti"] for b in r["bulgular"])


def test_vakia_numarasi():
    metin = re.sub(r"\n1\. ", "\n", ALTIN)
    metin = re.sub(r"\n   ", "\n", metin)
    assert ("VAKIA-NUMARA", "uyari") in kurallar(metin)


def test_asiri_vurgu_ve_uzun_alinti():
    vurgulu = ALTIN.replace("Müvekkil 24.02.2025", "**" + "Müvekkil çok önemli bir şey yaşamıştır. " * 8 + "**"
                            " Müvekkil 24.02.2025")
    assert ("VURGU-ASIRI", "uyari") in kurallar(vurgulu)
    alintili = ALTIN.replace("DELİLLER ", "> \"" + "Karar metninden çok uzun bir alıntı. " * 40 + "\"\n\nDELİLLER ")
    assert ("ALINTI-UZUN", "uyari") in kurallar(alintili)


def test_kesme_istisnalari_ve_hakimlik():
    # sulh ceza hâkimliği gerçekten bir hâkimliktir
    metin = ALTIN.replace("# İSTANBUL ASLİYE HUKUK MAHKEMESİNE", "# İSTANBUL 3. SULH CEZA HAKİMLİĞİNE")
    assert not any(k == "MAKAM-HAKIMLIK" for k, _ in kurallar(metin, "ceza"))


def test_yer_tutucu_bilgi_ve_bilinmeyen_tur():
    r = dilekce.denetle(ALTIN, "olmayan-tur")
    kodlar = {b["kural"] for b in r["bulgular"]}
    assert "TUR" in kodlar and "YERTUTUCU" in kodlar


@pytest.mark.parametrize("dosya,tur", [
    ("dava.md", "dava"), ("cevap.md", "cevap"), ("istinaf.md", "istinaf"), ("temyiz.md", "temyiz"),
    ("beyan-itiraz.md", "itiraz"), ("idari-dava.md", "idari_dava"), ("ihtarname.md", "ihtarname"),
])
def test_tur_sablonlari_denetimden_gecer(dosya, tur):
    """Skill'deki şablonlar denetleyiciyle çelişmemeli."""
    blok = re.search(r"```\n(.*?)```", (TURLER / dosya).read_text(encoding="utf-8"), re.S).group(1)
    r = dilekce.denetle(blok, tur)
    assert r["ozet"]["hata"] == 0, r["bulgular"]


def test_cok_anlamli_etiket():
    blok = ("# İSTANBUL BÖLGE ADLİYE MAHKEMESİ BAŞKANLIĞINA\n\nİSTİNAF EDEN DAVALI : [A]\n"
            "KARŞI TARAF DAVACI : [B]\n")
    bolumler = set(dilekce.denetle(blok, "istinaf")["ozet"]["bolumler"])
    assert {"istinaf_eden", "davali", "karsi_taraf", "davaci"} <= bolumler


# --- Ayrıştırıcı -----------------------------------------------------------------------

def test_ayristirici_paragraf_turleri():
    b = model.ayristir(ALTIN)
    turler = [p.tur for p in b.paragraflar]
    assert turler[0] == "baslik" and b.paragraflar[0].punto == model.BASLIK_PUNTO
    assert {"etiket", "devam", "govde", "numarali", "ic", "sag"} <= set(turler)
    etiket = next(p for p in b.paragraflar if p.tur == "etiket")
    assert etiket.parcalar[0].kalin and etiket.parcalar[1].metin == "\t:\t"
    numarali = next(p for p in b.paragraflar if p.tur == "numarali")
    assert numarali.parcalar[0].metin == "1.\t"
    assert any(pc.kalin and pc.metin == "Davalı koca zina etmiştir." for pc in numarali.parcalar)


def test_etiket_sutunu_en_uzun_etikete_gore():
    kisa = model.ayristir("DAVACI : a\nDAVALI : b\n")
    uzun = model.ayristir("İSTİNAF EDİLEN KARAR : a\nDAVALI : b\n")
    k = next(p for p in kisa.paragraflar if p.tur == "etiket")
    u = next(p for p in uzun.paragraflar if p.tur == "etiket")
    assert k.sekmeler[0] == pytest.approx(model.ETIKET_IKI_NOKTA, abs=0.1)
    assert model.ETIKET_IKI_NOKTA < u.sekmeler[0] <= model.ETIKET_EN_FAZLA
    assert u.sol_girinti == u.sekmeler[1] == -u.ilk_satir


def test_alinti_birlesir_ve_satir_ici():
    b = model.ayristir("> \"Birinci satır\n> ikinci satır\"\n")
    assert len(b.paragraflar) == 1 and b.paragraflar[0].tur == "alinti"
    assert b.paragraflar[0].metin == "\"Birinci satır ikinci satır\""
    assert [(p.metin, p.kalin, p.italik) for p in model.satir_ici("a **b** *c*")] == [
        ("a ", False, False), ("b", True, False), (" ", False, False), ("c", False, True)]


# --- UDF -------------------------------------------------------------------------------

def _udf_kok(yol):
    with zipfile.ZipFile(yol) as z:
        assert z.namelist() == ["content.xml"]
        return ET.fromstring(z.read("content.xml"))


def test_udf_yapisi_ve_ofsetler(tmp_path):
    yol = udf.yaz(model.ayristir(ALTIN), tmp_path / "d.udf")
    kok = _udf_kok(yol)
    assert kok.tag == "template" and kok.get("format_id") == "1.8"
    assert [c.tag for c in kok] == ["content", "properties", "elements", "styles"]
    metin = kok.find("content").text
    sayfa = kok.find("properties/pageFormat")
    assert float(sayfa.get("leftMargin")) == pytest.approx(model.KENAR_SOL, abs=0.1)
    assert float(sayfa.get("rightMargin")) == pytest.approx(model.KENAR_SAG, abs=0.1)
    assert kok.find("elements").get("resolver") == "hvl-default"

    # ofsetler UTF-16 birimidir, boşluksuz ve örtüşmesiz ardışıktır, her paragraf "\n" ile biter
    u16 = metin.encode("utf-16-le")
    beklenen = 0
    for p in kok.iter("paragraph"):
        parcalar = list(p.iter("content"))
        assert parcalar
        for c in parcalar:
            bas, uz = int(c.get("startOffset")), int(c.get("length"))
            assert bas == beklenen
            beklenen = bas + uz
            assert c.get("family") == model.YAZI_TIPI
        assert u16[2 * (beklenen - 1):2 * beklenen].decode("utf-16-le") == "\n"
    assert beklenen * 2 == len(u16)
    assert "İSTANBUL ASLİYE HUKUK MAHKEMESİNE" in metin


def test_udf_paragraf_ozellikleri(tmp_path):
    kok = _udf_kok(udf.yaz(model.ayristir(ALTIN), tmp_path / "d.udf"))
    paragraflar = kok.findall("elements/paragraph")          # gövde (altbilgi hariç)
    altbilgi = kok.find("elements")[-1]
    assert altbilgi.tag == "footer" and altbilgi.get("pageNumber-spec") == udf.SAYFA_NO_KODU
    assert int(altbilgi.find("paragraph/content").get("length")) == 1
    baslik = paragraflar[0]
    assert baslik.get("Alignment") == "1"
    assert next(baslik.iter("content")).get("size") == str(model.BASLIK_PUNTO)
    assert next(baslik.iter("content")).get("bold") == "true"
    assert all(float(p.get("LineSpacing")) == pytest.approx(model.SATIR_ARALIGI - 1) for p in paragraflar)
    # etiket: asılı girinti; sekmeler LeftIndent'e göre (UYAP editörü böyle ölçer)
    etiket = next(p for p in paragraflar if p.get("TabSet", "").count(",") == 1)
    sol = float(etiket.get("LeftIndent"))
    assert float(etiket.get("FirstLineIndent")) == pytest.approx(-sol)
    iki_nokta, deger = (float(t.split(":")[0]) for t in etiket.get("TabSet").split(","))
    assert iki_nokta < 0 < deger and sol + iki_nokta == pytest.approx(model.ETIKET_IKI_NOKTA, abs=0.2)


def test_udf_ozel_karakterler(tmp_path):
    metin = "# A MAHKEMESİNE\n\nİçerik ]]> & <etiket> \"tırnak\" 😀 ve \x07 kontrol.\n"
    kok = _udf_kok(udf.yaz(model.ayristir(metin), tmp_path / "x.udf"))
    icerik = kok.find("content").text
    assert "]]>" in icerik and "😀" in icerik and "\x07" not in icerik
    son = list(kok.iter("content"))[-1]
    assert (int(son.get("startOffset")) + int(son.get("length"))) * 2 == len(icerik.encode("utf-16-le"))


# --- DOCX ------------------------------------------------------------------------------

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def test_docx_bicim(tmp_path):
    yol = docx.yaz(model.ayristir(ALTIN), tmp_path / "d.docx")
    with zipfile.ZipFile(yol) as z:
        assert {"[Content_Types].xml", "_rels/.rels", "word/document.xml", "word/styles.xml"} <= set(z.namelist())
        belge = ET.fromstring(z.read("word/document.xml"))
        stiller = ET.fromstring(z.read("word/styles.xml"))
    mar = belge.find(f"{W}body/{W}sectPr/{W}pgMar")
    assert int(mar.get(f"{W}left")) == round(model.KENAR_SOL * 20)
    assert int(mar.get(f"{W}top")) == round(model.KENAR_UST * 20)
    assert stiller.find(f".//{W}rFonts").get(f"{W}ascii") == "Times New Roman"
    assert stiller.find(f".//{W}sz").get(f"{W}val") == "24"
    satirlar = {s.get(f"{W}line") for s in belge.iter(f"{W}spacing")}
    assert satirlar == {"360"}
    ilk = belge.find(f"{W}body/{W}p")
    assert ilk.find(f"{W}pPr/{W}jc").get(f"{W}val") == "center"
    assert ilk.find(f".//{W}sz").get(f"{W}val") == "28"
    assert any(r.find(f"{W}tab") is not None for r in belge.iter(f"{W}r"))
    with zipfile.ZipFile(yol) as z:
        altbilgi = z.read("word/footer1.xml").decode()
        iliski = z.read("word/_rels/document.xml.rels").decode()
    assert " PAGE " in altbilgi and "footer1.xml" in iliski
    assert belge.find(f"{W}body/{W}sectPr/{W}footerReference") is not None


# --- kaydet ----------------------------------------------------------------------------

def test_kaydet_ikisi_ve_yollar(tmp_path, monkeypatch):
    monkeypatch.setattr(dilekce, "varsayilan_klasor", lambda: tmp_path / "Dilekceler")
    r = dilekce.kaydet(ALTIN, "alt/ornek.udf", "ikisi")
    yollar = [Path(p) for p in r["dosyalar"]]
    assert [p.suffix for p in yollar] == [".udf", ".docx"]
    assert all(p.is_file() and p.parent == (tmp_path / "Dilekceler" / "alt").resolve() for p in yollar)
    r = dilekce.kaydet(ALTIN, str(tmp_path / "mutlak"), "docx")
    assert r["dosyalar"] == [str((tmp_path / "mutlak.docx").resolve())]
    r = dilekce.kaydet(ALTIN, None, "UDF")
    assert Path(r["dosyalar"][0]).name == "dilekce.udf"


def test_kaydet_hatali_girdi(tmp_path):
    with pytest.raises(ValueError):
        dilekce.kaydet(ALTIN, str(tmp_path / "a"), "pdf")
    with pytest.raises(ValueError):
        dilekce.kaydet("   ", str(tmp_path / "a"), "udf")


def test_mcp_araclari_kayitli():
    from acik_hukuk import server
    import asyncio
    adlar = {t.name for t in asyncio.run(server.mcp.list_tools())}
    assert {"dilekce_denetle", "dilekce_kaydet"} <= adlar


# --- İnceleme bulgularının regresyon testleri ------------------------------------------

def test_arz_ve_talep_iktisadi_anlamda_serbest():
    metin = ALTIN.replace("Komşu B bu konuda tanıklık etmeye hazırdır.",
                          "Kira bedeli bölgedeki arz ve talep durumuna uygundur.")
    assert not any(k == "SONUC-ARZ" for k, _ in kurallar(metin))
    for kalip in ("arz ederim.", "arz ve talep ederiz.", "arz olunur.", "arzederim."):
        assert ("SONUC-ARZ", "uyari") in kurallar(ALTIN.replace("vekil olarak talep ederim.", kalip))


def test_alinti_satirlari_hata_vermez():
    alinti = '> "Davalı vekili lehimize olan yerleşik içtihatları arz ederiz dedi."\n\nDELİLLER '
    r = dilekce.denetle(ALTIN.replace("DELİLLER ", alinti, 1), "dava")
    assert r["ozet"]["hata"] == 0, r["bulgular"]


@pytest.mark.parametrize("etiket,hatali", [
    ("İTİRAZ EDEN MÜŞTEKİ", False), ("İTİRAZ EDEN ŞÜPHELİ", False),
    ("BİLİRKİŞİ RAPORUNA İTİRAZ EDEN DAVALI", True), ("ARA KARARINA İTİRAZ EDEN DAVALI", True),
])
def test_itiraz_eden_sifati(etiket, hatali):
    metin = f"# İSTANBUL 3. SULH CEZA HAKİMLİĞİNE\n\n{etiket} : [A]\n"
    assert (("TARAF-SIFAT", "uyari") in kurallar(metin, "ceza")) is hatali


def test_kaydet_noktali_ad_klasor_ve_uzerine_yazmama(tmp_path):
    r = dilekce.kaydet(ALTIN, str(tmp_path / "Kira cevap 05.12.2026"), "udf")
    assert Path(r["dosyalar"][0]).name == "Kira cevap 05.12.2026.udf"
    r = dilekce.kaydet(ALTIN, str(tmp_path / "Kira cevap 05.12.2026.udf"), "udf")
    assert Path(r["dosyalar"][0]).name == "Kira cevap 05.12.2026-2.udf"
    r = dilekce.kaydet(ALTIN, str(tmp_path), "ikisi")
    assert [Path(p).parent for p in r["dosyalar"]] == [tmp_path.resolve()] * 2
    assert Path(r["dosyalar"][0]).name == "dilekce.udf"
    # ikisi: ad-2 her iki uzantı için birlikte seçilir
    (tmp_path / "ikili.docx").write_text("x")
    r = dilekce.kaydet(ALTIN, str(tmp_path / "ikili"), "ikisi")
    assert [Path(p).name for p in r["dosyalar"]] == ["ikili-2.udf", "ikili-2.docx"]
    assert (tmp_path / "ikili.docx").read_text() == "x"
    r = dilekce.kaydet(ALTIN, str(tmp_path / "ikili"), "docx", uzerine_yaz=True)
    assert Path(r["dosyalar"][0]).name == "ikili.docx"


def test_ek_listesi_etiket_degil():
    b = model.ayristir("EKLER:\nEK-1: Polis tutanağı (1 sayfa)\nEK 2: Vekâletname\n")
    assert [p.tur for p in b.paragraflar] == ["etiket", "govde", "govde"]


# --- Romen rakamlı şablon (harmanlama) ---------------------------------------------------

ROMEN = """# İSTANBUL ASLİYE HUKUK MAHKEMESİNE

DAVACILAR       : 1. [DAVACI 1]
                  2. [DAVACI 2]
VEKİLİ          : Av. [VEKİL]
DAVALI          : [DAVALI]
DAVA KONUSU     : Tapu iptali ve tescil davasıdır.
DAVA DEĞERİ     : 10.000,00 TL (fazlaya ilişkin haklar saklıdır)

## AÇIKLAMALAR

### I. Taşınmazın Mülkiyet Durumu

1. **Taşınmazda kat irtifakı kurulmamıştır.** Tapu kaydı (EK-1).

a) Birinci alt olgu,
b) İkinci alt olgu.

### II. Sözleşme

1. Sözleşme 18.02.1987 tarihlidir (EK-2).

## İHTİYATİ TEDBİR TALEBİ

Payların devri halinde telafisi güç zarar doğacaktır (HMK m.389).

DELİLLER        : 1. Tapu kaydı (EK-1)
CELBİ İSTENEN BELGELER : 1. Tapu Müdürlüğünden tedavül kayıtları
HUKUKİ SEBEPLER : TMK m.1025, HMK m.389
SONUÇ VE İSTEM  : Yukarıda açıklanan nedenlerle;

1. Dava konusu paylar üzerine ihtiyati tedbir konulmasına,
2. Davalı adına kayıtlı payın iptali ile davacılar adına tesciline,

karar verilmesini vekil olarak talep ederim.

>> [TARİH]
>> Davacılar Vekili
>> Av. [VEKİL]

EKLER:
EK-1: Tapu kaydı
EK-2: Sözleşme
EK-3: Vekâletname
"""


def test_romen_sablon_ayristirma():
    b = model.ayristir(ROMEN)
    turler = [p.tur for p in b.paragraflar]
    assert turler.count("bolum") == 2 and turler.count("altbaslik") == 2
    bolum = next(p for p in b.paragraflar if p.tur == "bolum")
    assert bolum.hizalama == model.ORTA and bolum.parcalar[0].kalin
    numara = next(p for p in b.paragraflar if p.tur == "numarali")
    assert numara.parcalar[0].kalin and numara.sol_girinti == pytest.approx(model.NUMARA_GIRINTI)
    alt = next(p for p in b.paragraflar if p.tur == "numarali" and p.parcalar[0].metin.startswith("a)"))
    assert alt.sol_girinti == pytest.approx(2 * model.NUMARA_GIRINTI) and not alt.parcalar[0].kalin


def test_romen_sablon_denetimi():
    r = dilekce.denetle(ROMEN, "dava")
    assert (r["ozet"]["hata"], r["ozet"]["uyari"]) == (0, 0), r["bulgular"]
    assert {"aciklamalar", "deger", "celp", "tedbir"} <= set(r["ozet"]["bolumler"])
    eksik = ROMEN.replace("## AÇIKLAMALAR\n", "")
    assert any(b["kural"] == "BOLUM-EKSIK" and "AÇIKLAMALAR" in b["alinti"]
               for b in dilekce.denetle(eksik, "dava")["bulgular"])


# --- Gevşetilmiş seviyeler ve yapay zekâ kalıpları ----------------------------------------

def test_uslup_kurallari_teslimi_engellemez():
    metin = (ALTIN.replace("# İSTANBUL ASLİYE HUKUK MAHKEMESİNE", "# İSTANBUL NÖBETÇİ ASLİYE HUKUK MAHKEMESİ'NE")
             .replace("vekil olarak talep ederim.", "arz ve talep ederim."))
    r = dilekce.denetle(metin, "dava")
    assert r["ozet"]["hata"] == 0 and r["gecti"] is True
    assert {"MAKAM-NOBETCI", "MAKAM-KESME", "SONUC-ARZ"} <= {b["kural"] for b in r["bulgular"]}


@pytest.mark.parametrize("cumle", [
    "Önemle belirtmek gerekir ki davalı ödeme yapmamıştır.",
    "Unutulmamalıdır ki sözleşme yazılıdır.",
    "Bu husus kritik bir öneme sahiptir.",
    "Davalının kusuru açıkça ortadadır.",
    "Kuşkusuz davalı süreyi kaçırmıştır.",
    "Davalı sadece ödemeyi geciktirmemiş, aynı zamanda teminatı da iade etmemiştir.",
    "Sonuç olarak davalı borçludur.",
    "Peki davalı neden ödeme yapmamıştır?",
])
def test_yz_kalip_yakalanir(cumle):
    metin = ALTIN.replace("Komşu B bu konuda tanıklık etmeye hazırdır.", cumle)
    assert ("YZ-KALIP", "uyari") in kurallar(metin)


def test_yz_kalip_alintida_ve_hukuki_baglacta_sessiz():
    metin = ALTIN.replace("Komşu B bu konuda tanıklık etmeye hazırdır.",
                          "Nitekim komşu B de aynı olayı görmüştür. Kaldı ki bu itibarla ödeme yapılmamıştır.")
    assert not any(k.startswith("YZ-") for k, _ in kurallar(metin))
    alinti = ALTIN.replace("DELİLLER ", '> "Şüphesiz bu husus kritik bir öneme sahiptir."\n\nDELİLLER ', 1)
    assert not any(k == "YZ-KALIP" for k, _ in kurallar(alinti))


def test_yz_baglac_ve_tire_yogunlugu():
    ek = "Bu bağlamda ödeme yapılmamıştır. Öte yandan ihtar da cevapsız kalmıştır. Bu çerçevede faiz işlemiştir."
    assert ("YZ-BAGLAC", "uyari") in kurallar(ALTIN.replace("Komşu B bu konuda tanıklık etmeye hazırdır.", ek))
    tire = "Davalı — ihtara rağmen — ödeme yapmamıştır."
    assert ("YZ-TIRE", "uyari") in kurallar(ALTIN.replace("Komşu B bu konuda tanıklık etmeye hazırdır.", tire))


def test_vekalet_ucreti_bendi_serbest():
    metin = ALTIN.replace(
        "boşanmalarına karar verilmesini vekil olarak talep ederim.",
        "boşanmalarına, yargılama giderleri ile vekâlet ücretinin davalıya yükletilmesine karar verilmesini "
        "vekil olarak talep ederim.")
    assert metin != ALTIN
    r = dilekce.denetle(metin, "dava")
    assert (r["ozet"]["hata"], r["ozet"]["uyari"]) == (0, 0), r["bulgular"]
