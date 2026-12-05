"""Kural tabanlı dilekçe denetleyicisi.

Metni değiştirmez; bulgu listesi döndürür. Kurallar Av. Ufuk Tekin'in *Dilekçe Yazım
Teknikleri* eğitimindeki ilkelerle usul kanunlarının biçim hükümlerine dayanır (HMK 119,
129, 342, 364; İYUK 3, 48; HMK 32/2, 332; TCK 128; TBB Meslek Kuralları m.5-6).
Kurallar bilinçli olarak dar tutulur: her bulgu nedenini ve önerisini söyler; uyarıyı
gerekçesiyle bırakmak avukatın kararıdır.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass

from .model import etiket_mi

HATA, UYARI, BILGI = "hata", "uyari", "bilgi"

_BUYUK = str.maketrans({"i": "İ", "ı": "I"})
_KUCUK = str.maketrans({"I": "ı", "İ": "i"})


def tr_buyuk(s: str) -> str:
    return s.translate(_BUYUK).upper()


def tr_kucuk(s: str) -> str:
    return s.translate(_KUCUK).lower()


_ASCII = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def _yalin(s: str) -> str:
    """Karşılaştırma için: Türkçe küçük harf, ASCII'ye katlanmış (\"SONUÇ VE İSTEM\" → \"sonuc ve istem\")."""
    return tr_kucuk(s).translate(_ASCII)


@dataclass
class Bulgu:
    kural: str
    seviye: str
    satir: int
    alinti: str
    oneri: str


# --- Bölüm adları (eşanlamlılar) -------------------------------------------------------

BOLUMLER = {
    "davaci": ("davaci", "davacilar", "karsi davali", "istinaf eden davaci", "temyiz eden davaci",
               "istinaf karsi taraf davaci", "karsi taraf davaci", "davaci karsi davali"),
    "davali": ("davali", "davalilar", "karsi davaci", "istinaf eden davali", "temyiz eden davali",
               "karsi taraf davali", "davali karsi davaci"),
    "vekil": ("vekili", "vekilleri", "davaci vekili", "davali vekili"),
    "konu": ("konu", "konusu", "dilekcenin konusu", "davanin konusu", "dava konusu", "talep konusu",
             "istinaf konusu", "temyiz konusu"),
    "aciklamalar": ("aciklamalar", "aciklama", "olaylar", "vakialar", "istinaf sebepleri",
                    "temyiz sebepleri", "istinaf nedenleri", "temyiz nedenleri", "itiraz sebepleri",
                    "itirazlarimiz", "savunmalarimiz", "cevaplarimiz", "beyanlarimiz",
                    "aciklamalar ve istinaf sebepleri", "aciklamalar ve temyiz sebepleri"),
    "deliller": ("deliller", "hukuki deliller", "delil", "delillerimiz"),
    "dayanak": ("hukuki sebepler", "hukuki nedenler", "hukuki dayanaklar", "hukuki sebep",
                "hukuki dayanak", "yasal dayanaklar", "yasal nedenler"),
    "sonuc": ("sonuc ve istem", "sonuc ve talep", "netice ve talep", "netice-i talep", "neticei talep",
              "netice i talep", "istem sonucu", "talep sonucu", "sonuc", "istem", "talep", "netice"),
    "dosya": ("dosya no", "dosya numarasi", "esas no", "dosya", "sorusturma no", "e."),
    "karar": ("karar", "istinaf edilen karar", "temyiz edilen karar", "itiraz edilen karar",
              "kararin tarihi ve sayisi", "karar tarihi ve sayisi", "karari veren mahkeme", "kararin ozeti"),
    "teblig": ("teblig tarihi", "kararin teblig tarihi", "teblig", "yazili bildirim tarihi",
               "islemin teblig tarihi", "ogrenme tarihi"),
    "istinaf_eden": ("istinaf eden", "istinaf eden davaci", "istinaf eden davali", "istinaf yoluna basvuran"),
    "temyiz_eden": ("temyiz eden", "temyiz eden davaci", "temyiz eden davali"),
    "karsi_taraf": ("karsi taraf", "karsi taraf davaci", "karsi taraf davali", "aleyhine istinaf edilen",
                    "aleyhine temyiz edilen", "istinaf karsi taraf davaci", "istinaf karsi taraf davali"),
    "sikayetci": ("sikayetci", "musteki", "suctan zarar goren", "katilan", "sanik", "supheli",
                  "itiraz eden", "talep eden", "tutuklu", "hukumlu"),
    "ihtar_eden": ("ihtar eden", "keside eden", "kesideci", "ihtarname keside eden"),
    "muhatap": ("muhatap", "muhataplar", "ihtar edilen", "muhatap (ihtar edilen)"),
    "deger": ("dava degeri", "harca esas deger", "deger"),
    "celp": ("celbi talep edilen belgeler", "celbi istenen belgeler", "celbi gereken belgeler",
             "getirtilecek belgeler", "celp talebi"),
    "bilirkisi": ("delil tespiti", "bilirkisi incelemesi talebi", "kesif ve bilirkisi incelemesi talebi",
                  "delil tespiti / bilirkisi incelemesi talebi", "kesif talebi"),
    "tedbir": ("ihtiyati tedbir talebi", "ihtiyati tedbir talebimiz", "ivedi ihtiyati tedbir talebi",
               "ivedi ihtiyati tedbir talebimiz", "tedbir talebi", "yurutmenin durdurulmasi talebi",
               "ihtiyati haciz talebi"),
}

# (zorunlu bölümler, seviye) — HMK 119/129/342/364, İYUK 3; diğerleri Tekin'in şablonu
TUR_KURALLARI: dict[str, list[tuple[str, str]]] = {
    "dava": [("makam", HATA), ("davaci", HATA), ("davali", HATA), ("konu", HATA), ("aciklamalar", HATA),
             ("deliller", HATA), ("dayanak", UYARI), ("sonuc", HATA), ("imza", HATA)],
    "cevap": [("makam", HATA), ("dosya", UYARI), ("davaci", HATA), ("davali", HATA), ("konu", UYARI),
              ("aciklamalar", HATA), ("deliller", HATA), ("dayanak", UYARI), ("sonuc", HATA), ("imza", HATA)],
    "istinaf": [("makam", HATA), ("dosya", UYARI), ("istinaf_eden", HATA), ("karsi_taraf", HATA),
                ("karar", HATA), ("teblig", HATA), ("aciklamalar", HATA), ("sonuc", HATA), ("imza", HATA)],
    "temyiz": [("makam", HATA), ("dosya", UYARI), ("temyiz_eden", HATA), ("karsi_taraf", HATA),
               ("karar", HATA), ("teblig", HATA), ("aciklamalar", HATA), ("sonuc", HATA), ("imza", HATA)],
    "beyan": [("makam", HATA), ("dosya", HATA), ("konu", UYARI), ("aciklamalar", UYARI), ("sonuc", UYARI),
              ("imza", HATA)],
    "idari_dava": [("makam", HATA), ("davaci", HATA), ("davali", HATA), ("konu", HATA), ("teblig", HATA),
                   ("aciklamalar", HATA), ("deliller", UYARI), ("dayanak", UYARI), ("sonuc", HATA), ("imza", HATA)],
    "ceza": [("makam", HATA), ("konu", UYARI), ("aciklamalar", HATA), ("sonuc", HATA), ("imza", HATA)],
    "ihtarname": [("ihtar_eden", HATA), ("muhatap", HATA), ("konu", UYARI), ("imza", HATA)],
    "diger": [("makam", UYARI), ("imza", UYARI)],
}
TUR_ESANLAM = {
    "dava": "dava", "dava_dilekcesi": "dava",
    "cevap": "cevap", "cevap_dilekcesi": "cevap", "cevaba_cevap": "cevap", "ikinci_cevap": "cevap",
    "istinafa_cevap": "beyan", "temyize_cevap": "beyan",
    "istinaf": "istinaf", "temyiz": "temyiz",
    "beyan": "beyan", "itiraz": "beyan", "bilirkisi_itiraz": "beyan", "ara_karar_itiraz": "beyan",
    "islah": "beyan", "delil": "beyan",
    "idari_dava": "idari_dava", "idari": "idari_dava", "iptal_davasi": "idari_dava", "tam_yargi": "idari_dava",
    "vergi_davasi": "idari_dava",
    "ceza": "ceza", "sikayet": "ceza", "tutukluluga_itiraz": "ceza", "savunma": "ceza",
    "ihtarname": "ihtarname", "diger": "diger",
}

BOLUM_ADI = {
    "makam": "makam başlığı (# … MAHKEMESİNE)", "imza": "imza bloğu (>> Av. …)", "davaci": "DAVACI",
    "davali": "DAVALI", "konu": "KONU", "aciklamalar": "AÇIKLAMALAR", "deliller": "DELİLLER",
    "dayanak": "HUKUKİ SEBEPLER", "sonuc": "SONUÇ VE İSTEM", "dosya": "DOSYA NO",
    "karar": "KARAR (mahkeme, tarih, sayı)", "teblig": "TEBLİĞ TARİHİ", "istinaf_eden": "İSTİNAF EDEN …",
    "temyiz_eden": "TEMYİZ EDEN …", "karsi_taraf": "KARŞI TARAF …",
    "ihtar_eden": "İHTAR EDEN (KEŞİDECİ)", "muhatap": "MUHATAP",
}
DAYANAK = {
    "makam": "HMK m.119/1-a", "davaci": "HMK m.119/1-b", "davali": "HMK m.119/1-b",
    "konu": "HMK m.119/1-d", "aciklamalar": "HMK m.119/1-e", "deliller": "HMK m.119/1-f",
    "dayanak": "HMK m.119/1-g", "sonuc": "HMK m.119/1-ğ", "imza": "HMK m.119/1-h",
    "karar": "HMK m.342/2-c, m.364/2-c", "teblig": "HMK m.342/2-ç, m.364/2-d; İYUK m.3/2-c",
    "istinaf_eden": "HMK m.342/2-a", "temyiz_eden": "HMK m.364/2-a", "karsi_taraf": "HMK m.342/2-a, m.364/2-a",
}


# --- Ayrıştırma ------------------------------------------------------------------------

@dataclass
class _Bolum:
    anahtar: str | None
    etiket: str
    satir: int
    metin: str


def _anahtarlar(etiket: str) -> list[str]:
    """Etiketin karşıladığı bölümler; ilk eleman birincil bölümdür.

    "İSTİNAF EDEN DAVALI" hem istinaf_eden hem davali; "KEŞİDECİ (İHTAR EDEN)" hem parantez dışı
    hem içi olarak aranır.
    """
    y = re.sub(r"\s+", " ", _yalin(etiket)).strip(" .")
    adaylar = [y] + [p.strip(" .") for p in re.split(r"[()/]", y) if p.strip(" .")]
    sonuc: list[str] = []
    for aday in adaylar:
        for anahtar, adlar in BOLUMLER.items():
            if aday in adlar and anahtar not in sonuc:
                sonuc.append(anahtar)
    if not sonuc:
        for anahtar in ("sonuc", "aciklamalar", "deliller", "dayanak", "konu", "teblig", "karar"):
            if any(y.startswith(ad) for ad in BOLUMLER[anahtar] if len(ad) > 4):
                sonuc.append(anahtar)
                break
    return sonuc


def _anahtar(etiket: str) -> str | None:
    a = _anahtarlar(etiket)
    return a[0] if a else None


def _bolumle(satirlar: list[str]) -> tuple[list[_Bolum], list[tuple[int, str]], list[tuple[int, str]]]:
    bolumler: list[_Bolum] = []
    basliklar: list[tuple[int, str]] = []
    imza: list[tuple[int, str]] = []
    gecerli: _Bolum | None = None
    for no, ham in enumerate(satirlar, start=1):
        s = ham.strip()
        if s.startswith("### "):           # Romen rakamlı ara başlık: bölümü bölmez
            continue
        if s.startswith("## "):            # ortalı bölüm başlığı ("## AÇIKLAMALAR")
            baslik = s[3:].strip().rstrip(":").strip()
            gecerli = _Bolum(_anahtar(baslik), baslik, no, "")
            bolumler.append(gecerli)
            continue
        if s.startswith("# ") or s == "#":
            basliklar.append((no, s[1:].strip()))
            gecerli = None
            continue
        if s.startswith(">>"):
            imza.append((no, s[2:].strip()))
            gecerli = None
            continue
        m = None if ham[:1].isspace() else etiket_mi(s)
        if m:
            etiket = m.group("etiket").strip()
            gecerli = _Bolum(_anahtar(etiket), etiket, no, m.group("deger").strip())
            bolumler.append(gecerli)
            continue
        if gecerli is not None:
            gecerli.metin += "\n" + ham
    return bolumler, basliklar, imza


# --- Kurallar --------------------------------------------------------------------------

_HAKIMLIK_ISTISNA = ("sulh ceza", "infaz", "icra ceza", "tutukluluk", "cocuk hakimligi", "sorusturma")
_TARAF_KELIMELERI = ("davaci", "davali", "sanik", "supheli", "musteki", "katilan", "sikayetci")
_TARAF_ICERIK = ("rapora itiraz", "raporuna itiraz", "kararina itiraz", "karara itiraz", "cevap", "cevaba", "beyan", "rapor", "kararina", "veren", "sunan", "dilekce",
                 "talep eden davali", "talep eden davaci")
_KISISEL_HATA = re.compile(
    r"\b(bizden|borcumuz(?:un|u|a)?|borçlarımız\w*|alacağımız\w*|alacaklarımız\w*|mallarımız\w*|"
    r"aleyhimize|lehimize|şirketimiz\w*|zararımız\w*|ödememiz\w*)\b", re.IGNORECASE)
_KISISEL_UYARI = re.compile(r"\b(bize|bizim|bizi)\b", re.IGNORECASE)
_VEKIL_SALDIRI = re.compile(
    r"vekil\w*\s+(?:\S+\s+){0,5}?(yalan\w*|çete\w*|sahtekar\w*|dolandırıcı\w*|yalancı\w*|"
    r"hilekar\w*|kötü\s?niyetli\w*|cahil\w*|bilgisiz\w*)", re.IGNORECASE)
_AGIR_SOZ = re.compile(
    r"\b(ahlaksız\w*|şerefsiz\w*|ayyaş\w*|yalancı\w*|sahtekar\w*|dolandırıcı\w*|aşağılık\w*|"
    r"utanmaz\w*|haysiyetsiz\w*|namussuz\w*|psikopat\w*|deli\b)", re.IGNORECASE)
_KAYNAKSIZ = re.compile(
    r"(yerleşik\s+(içtihat|uygulama|karar)\w*|içtihatlar\w*\s+(da\s+)?(bu\s+yönde|sabit)|"
    r"yargıtay\w*\s+(\S+\s+){0,3}?kararlarında|emsal\s+kararlar\w*|"
    r"yüksek\s+mahkeme\s+kararlarında|istikrar\s+kazanmış\s+\S*\s*(içtihat|karar)\w*)", re.IGNORECASE)
_KUNYE = re.compile(r"(\bE\.\s?:?\s?\d{4}\s?/\s?\d+|\bEsas\b|\bK\.\s?:?\s?\d{4}\s?/\s?\d+|\d{4}/\d+\s+E\.)")
_GEREKSIZ = [
    (re.compile(r"belirtmek\s+ister(im|iz)\s+ki", re.I), "\"belirtmek isteriz ki\" — doğrudan söyle"),
    (re.compile(r"şunu\s+(da\s+)?belirtmek\s+(gerekir|isteriz|isterim)\s+ki", re.I), "dolaylı giriş — doğrudan söyle"),
    (re.compile(r"ifade\s+etmek\s+ister(im|iz)", re.I), "\"ifade etmek isteriz\" — doğrudan söyle"),
    (re.compile(r"\b\w+(mış|miş|muş|müş)\s+değil(dir)?\b", re.I),
     "dolaylı olumsuz (\"gitmiş değildir\" → \"gitmemiştir\")"),
    (re.compile(r"\byanlış\s+değil(dir)?\b", re.I), "\"yanlış değildir\" → \"doğrudur\""),
    (re.compile(r"\bdoğru\s+değil(dir)?\b", re.I), "\"doğru değildir\" → \"yanlıştır\""),
    (re.compile(r"\bhiçbir\s+şekil\s+ve\s+surette\b", re.I), "\"hiçbir şekil ve surette\" — \"hiçbir şekilde\" yeter"),
    (re.compile(r"\btamamen\s+ve\s+kesinlikle\b|\bkesinlikle\s+ve\s+kesinlikle\b", re.I), "pekiştirme ikilemesi"),
    (re.compile(r"\bvarlıklı\s+ve\s+zengin\b", re.I), "eşanlamlı ikileme"),
    (re.compile(r"\bhaksız\s+ve\s+hukuka\s+aykırı\b", re.I),
     "kalıp ikileme — hangisi olduğunu somut olarak göster"),
]
# Yapay zekâ metinlerine özgü kalıplar: hukuk diline yabancı, içeriği olmayan dolgu ifadeler
_YZ_KALIP = [
    (re.compile(r"\b(önemle|özellikle)\s+(belirtmek|vurgulamak|altını\s+çizmek)\s+(gerekir|isteriz|isterim)", re.I),
     "dolgu giriş; vakıayı doğrudan yaz"),
    (re.compile(r"\baltını\s+çiz(mek|eriz|erim|mek\s+gerekir)\b", re.I), "dolgu ifade; doğrudan yaz"),
    (re.compile(r"\bunutulmamalıdır\s+ki\b|\bgöz\s+ardı\s+edilmemelidir\b", re.I),
     "öğüt tonu; hâkime ne düşüneceğini söyleme, vakıayı ve delili göster"),
    (re.compile(r"\b(büyük|kritik|hayati|son\s+derece\s+büyük)\s+(bir\s+)?önem(e\s+sahip|\s+taşı\w*)", re.I),
     "soyut önem vurgusu; neden önemli olduğunu somut sonuçla göster"),
    (re.compile(r"\bkilit\s+(bir\s+)?(rol|öneme?)\b", re.I), "çeviri kokan kalıp; somut etkiyi yaz"),
    (re.compile(r"\b(açıkça\s+ortadadır|aşik[âa]rdır|tartışmasızdır|yadsınamaz\w*|inkâr\s+edilemez\w*)", re.I),
     "ispat yerine kesinlik iddiası; delile bağla (\"… EK-2'deki sözleşmenin 4. maddesinden anlaşılmaktadır\")"),
    (re.compile(r"\b(şüphesiz|kuşkusuz|elbette)\b", re.I), "gereksiz pekiştirme"),
    (re.compile(r"\b(yalnızca|sadece)\b[^.]{1,80}?\baynı\s+zamanda\b|\b\w+(makla|mekle)\s+kalma\w*", re.I),
     "\"yalnızca … değil, aynı zamanda …\" kalıbı; iki vakıayı ayrı cümlelerle yaz"),
    (re.compile(r"\b(kapsamlı|derinlemesine|bütüncül)\s+(bir\s+)?(şekilde|biçimde|olarak|inceleme|değerlendirme)", re.I),
     "içi boş nitelendirme; neyin incelendiğini yaz"),
    (re.compile(r"(^|[.!?]\s+)(özetle|kısacası|sonuç\s+olarak|nihayetinde|tüm\s+bu\s+(bilgiler|açıklamalar)\s+ışığında)\b", re.I),
     "paragraf sonu özet kalıbı; dilekçede özet yalnız sonuç ve istemdedir"),
    (re.compile(r"(^|[.!?]\s+)(peki|acaba)\b[^.?]*\?", re.I), "retorik soru; iddiayı düz cümleyle kur"),
]
_YZ_BAGLAC = re.compile(r"\b(bu\s+bağlamda|bu\s+çerçevede|bu\s+noktada|bu\s+doğrultuda|öte\s+yandan|"
                        r"bununla\s+birlikte|ayrıca\s+belirtmek\s+gerekir)\b", re.I)
# yalnız hitap kalıpları; iktisattaki "arz ve talep (durumu)" yakalanmaz
_ARZ = re.compile(r"\barz\s+(ve\s+talep\s+)?eder(im|iz)\b|\barz\s+olunur\b|\barzeder(im|iz)\b|"
                  r"\barz-ı\s+hal\b|\barz\s+ve\s+beyan\s+eder(im|iz)\b", re.I)
_RICA = re.compile(r"\brica\s+eder(im|iz)\b", re.I)
_MASRAF = re.compile(r"(vek[âa]let\s+ücret\w*|yargılama\s+gider\w*|masraf\w*)[^.]{0,120}?"
                     r"(yüklet\w*|yüklen\w*|tahmil\w*|ödetil\w*|karşı\s+taraf\w*\s+üzerin\w*)", re.I)
_GEREKCE = re.compile(r"\b(çünkü|zira|kötü\s?niyet\w*|açıkça\s+haksız|yalan\w*)\b", re.I)
_EDERIZ = re.compile(r"\btalep\s+ederiz\b", re.I)
_UNVAN = re.compile(r"(?<![\wÇĞİÖŞÜçğıöşü])(AV\.|av\.)")
_BUYUK_KELIME = re.compile(r"\b[A-ZÇĞİÖŞÜÂÎÛ]{2,}\b")
_YER_TUTUCU = re.compile(r"\[[^\]\n]{1,40}\]")


def _kisa(s: str, n: int = 90) -> str:
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def _alinti_mi(satir: str) -> bool:
    s = satir.strip()
    return s.startswith(">") and not s.startswith(">>")


def _satir_bul(satirlar: list[str], desen: re.Pattern, bas: int = 1) -> list[tuple[int, re.Match]]:
    """Deseni satır satır arar; blok alıntı ("> …") satırlarını atlar: alıntı aynen kopyalanır."""
    sonuc = []
    for no in range(bas, len(satirlar) + 1):
        if _alinti_mi(satirlar[no - 1]):
            continue
        for m in desen.finditer(satirlar[no - 1]):
            sonuc.append((no, m))
    return sonuc


def denetle(metin: str, tur: str = "dava") -> dict:
    tur_anahtari = TUR_ESANLAM.get(_yalin(tur).replace(" ", "_").replace("-", "_"), None)
    bulgular: list[Bulgu] = []
    if tur_anahtari is None:
        bulgular.append(Bulgu("TUR", BILGI, 0, tur, f"Bilinmeyen tür; 'diger' kuralları uygulandı. "
                              f"Türler: {', '.join(sorted(set(TUR_ESANLAM)))}"))
        tur_anahtari = "diger"

    satirlar = metin.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    bolumler, basliklar, imza = _bolumle(satirlar)
    var = {a for b in bolumler for a in _anahtarlar(b.etiket)}
    if basliklar:
        var.add("makam")
    if any(re.search(r"\bAv\.\s*\S", s) for _, s in imza) or (
            tur_anahtari == "ihtarname" and imza):
        var.add("imza")

    def ekle(kural, seviye, satir, alinti, oneri):
        bulgular.append(Bulgu(kural, seviye, satir, _kisa(alinti), oneri))

    # 1) Bölüm varlığı
    for bolum, seviye in TUR_KURALLARI[tur_anahtari]:
        if bolum in var:
            continue
        if bolum == "davaci" and tur_anahtari in ("dava", "cevap", "idari_dava") and "istinaf_eden" in var:
            continue
        dayanak = DAYANAK.get(bolum, "Tekin şablonu")
        ekle("BOLUM-EKSIK", seviye, 0, BOLUM_ADI.get(bolum, bolum),
             f"Bu türde ({tur_anahtari}) beklenen bölüm yok: {BOLUM_ADI.get(bolum, bolum)} ({dayanak}).")

    # 2) Makam başlığı
    for no, baslik in basliklar:
        y = _yalin(baslik)
        if re.search(r"\bsayin\b", y):
            ekle("MAKAM-SAYIN", UYARI, no, baslik, "Başlıkta saygı ifadesi olmaz: \"Sayın\" kaldırılmalı.")
        if "nobetci" in y:
            ekle("MAKAM-NOBETCI", UYARI, no, baslik,
                 "\"Nöbetçi\" UYAP öncesi tevzi tabiridir; kaldır (ör. İSTANBUL ASLİYE HUKUK MAHKEMESİNE).")
        if re.search(r"hakimlig", y) and not any(i in y for i in _HAKIMLIK_ISTISNA):
            ekle("MAKAM-HAKIMLIK", UYARI, no, baslik,
                 "Mahkemeye \"Hâkimliği\" diye hitap edilmez (hâkimlik yalnız sulh ceza, infaz, icra ceza "
                 "gibi hâkimlik teşkilatlarıdır): \"… MAHKEMESİNE\".")
        if re.search(r"[A-ZÇĞİÖŞÜa-zçğıöşü]['’][A-ZÇĞİÖŞÜa-zçğıöşü]", baslik):
            ekle("MAKAM-KESME", UYARI, no, baslik,
                 "Kurum adlarına gelen ek kesmeyle ayrılmaz: \"MAHKEMESİ'NE\" → \"MAHKEMESİNE\".")
        if re.search(r"dairesi\s+baskanligina", y):
            ekle("MAKAM-DAIRE", UYARI, no, baslik,
                 "Kanun yolu dilekçesinde daireye değil kurum başkanlığına hitap edilir "
                 "(\"… BÖLGE ADLİYE MAHKEMESİ BAŞKANLIĞINA\", \"DANIŞTAY BAŞKANLIĞINA\"); daireyi mahkeme belirler.")
    if basliklar:
        tum_baslik = _yalin(" ".join(b for _, b in basliklar))
        if tur_anahtari == "idari_dava" and "baskanligina" not in tum_baslik and "mahkemesine" not in tum_baslik:
            ekle("MAKAM-IDARI", UYARI, basliklar[0][0], basliklar[0][1],
                 "İdari dava, mahkeme başkanlığına hitaben açılır (İYUK m.3/1): \"… İDARE MAHKEMESİ BAŞKANLIĞINA\". "
                 "Tevziden sonraki dilekçeler doğrudan mahkemeye (\"İSTANBUL 5. İDARE MAHKEMESİNE\").")
        elif tur_anahtari == "idari_dava" and "baskanligina" not in tum_baslik:
            ekle("MAKAM-IDARI", BILGI, basliklar[0][0], basliklar[0][1],
                 "Dava açılıyorsa hitap başkanlığa olmalı (İYUK m.3/1); tevzi edilmiş dosyada mahkemeye hitap doğrudur.")
        if "danistay" in tum_baslik and "danistay baskanligina" not in tum_baslik:
            ekle("MAKAM-IDARI", UYARI, basliklar[0][0], basliklar[0][1],
                 "Danıştay'a temyiz dilekçesi \"DANIŞTAY BAŞKANLIĞINA\" hitaben yazılır (İYUK m.48/1).")

    # 3) Taraf sıfatı
    for b in bolumler:
        y = _yalin(b.etiket)
        if any(k in y for k in _TARAF_KELIMELERI) and any(k in y for k in _TARAF_ICERIK):
            ekle("TARAF-SIFAT", UYARI, b.satir, b.etiket,
                 "Bu bölüme yalnız taraf sıfatı yazılır (DAVACI, DAVALI, İSTİNAF EDEN DAVALI…); "
                 "dilekçenin içeriği KONU bölümüne aittir (HMK m.342/2-a, m.364/2-a).")

    # 4) Konu
    for b in bolumler:
        if b.anahtar != "konu":
            continue
        icerik = re.sub(r"\s+", " ", b.metin).strip()
        if len(icerik) > 260:
            ekle("KONU-UZUN", UYARI, b.satir, icerik,
                 "Konu bir özet değildir; \"Bu ne dilekçesi?\" sorusunun kısa cevabı olmalı "
                 "(ör. \"24.11.2017 tarihli bilirkişi raporuna itirazlarımızdır.\").")
        if re.search(r"\b(çünkü|zira|nedeniyle|sebebiyle)\b", icerik, re.I) and len(icerik) > 120:
            ekle("KONU-GEREKCE", UYARI, b.satir, icerik, "Konu bölümünde gerekçe olmaz; gerekçe AÇIKLAMALAR'a.")
        if tur_anahtari == "idari_dava" and not re.search(r"\d|\[", icerik):
            ekle("KONU-IDARI", UYARI, b.satir, icerik or b.etiket,
                 "İdari davada iptali istenen işlem tarih ve sayısıyla konuda yazılmalı "
                 "(ör. \"Davalı … Belediyesinin 03.09.2017 tarih ve 247 sayılı kamulaştırma kararının iptali davasıdır.\").")

    # 5) Açıklamalarda vakıa numarası
    if tur_anahtari in ("dava", "cevap", "idari_dava", "istinaf", "temyiz"):
        for b in bolumler:
            if b.anahtar == "aciklamalar" and len(b.metin.strip()) > 200 \
                    and not re.search(r"^\s*(\d{1,3}[.)]|[a-zçğıöşü][.)]|-)\s", b.metin, re.M):
                ekle("VAKIA-NUMARA", UYARI, b.satir, b.etiket,
                     "Vakıalar sıra numarası altında açık özetle yazılır (HMK m.119/1-e, m.129/1-d); "
                     "her paragrafa değil her vakıaya numara ver.")

    # 6) Hukuki sebepler madde düzeyinde mi
    for b in bolumler:
        if b.anahtar == "dayanak":
            icerik = (b.metin or "").strip()
            if icerik and not re.search(r"\d", icerik):
                ekle("DAYANAK-ADSIZ", UYARI, b.satir, icerik,
                     "Yalnız kanun adları (\"HMK, TMK\") yazılmaz; madde düzeyinde göster (\"TMK m.166/1, HMK m.119\").")

    # 7) Sonuç bölümü
    sonuc_bolumleri = [b for b in bolumler if b.anahtar == "sonuc"]
    for b in sonuc_bolumleri:
        govde = b.metin
        for desen, kural, seviye, oneri in (
            (_MASRAF, "SONUC-MASRAF", UYARI,
             "Yargılama giderlerine (vekâlet ücreti dahil) mahkemece resen hükmedilir (HMK m.332/1, m.323/1-ğ); "
             "ayrıca istemek gerekmez. Avukat tercihiyle bırakılabilir."),
            (_GEREKCE, "SONUC-GEREKCE", UYARI,
             "Sonuç bölümünde gerekçe, ajitasyon ya da karşı tarafa nitelendirme olmaz; hâkim burayı hüküm "
             "fıkrasına aynen alabilmeli."),
        ):
            m = desen.search(govde)
            if m:
                ekle(kural, seviye, b.satir, m.group(0), oneri)
        if len(re.sub(r"\s+", " ", govde)) > 1500:
            ekle("SONUC-UZUN", UYARI, b.satir, b.etiket,
                 "Sonuç ve istem uzun; yalnız talepleri net, sade ve numaralı yaz.")

    # 8) Metin geneli kalıplar
    for no, m in _satir_bul(satirlar, _ARZ):
        ekle("SONUC-ARZ", UYARI, no, satirlar[no - 1],
             "\"Arz etmek\" hiyerarşi bildirir; avukatla mahkeme arasında hiyerarşi yoktur ve hak talebiyle "
             "bağdaşmaz: \"talep ederim\".")
    for no, m in _satir_bul(satirlar, _EDERIZ):
        ekle("SONUC-EDERIZ", UYARI, no, satirlar[no - 1],
             "Vekil olarak tekil: \"… karar verilmesini vekil olarak talep ederim.\"")
    for no, m in _satir_bul(satirlar, _RICA):
        ekle("SONUC-RICA", UYARI, no, satirlar[no - 1], "\"Rica\" da hiyerarşik bir ifadedir: \"talep ederim\".")
    for no, m in _satir_bul(satirlar, _KISISEL_HATA):
        ekle("KISISEL-ZAMIR", UYARI, no, m.group(0),
             "Dava kişiselleştirilmez; vekil müvekkilin işini görür (TBK m.502): \"bizden\" → \"müvekkilden\", "
             "\"mallarımızı\" → \"müvekkilin mallarını\".")
    for no, m in _satir_bul(satirlar, _KISISEL_UYARI):
        if not satirlar[no - 1].strip().startswith(">"):
            ekle("KISISEL-ZAMIR", UYARI, no, m.group(0),
                 "Birinci çoğul şahıs müvekkil yerine kullanılmamalı (\"bize\" → \"müvekkile\").")
    for no, m in _satir_bul(satirlar, _VEKIL_SALDIRI):
        ekle("VEKIL-SALDIRI", HATA, no, m.group(0),
             "Meslektaşa yönelik kişisel nitelendirme yapılmaz; karşı vekil müvekkilinden aldığı bilgiyi aktarır "
             "(TBB Meslek Kuralları m.5-6).")
    for no, m in _satir_bul(satirlar, _AGIR_SOZ):
        if not satirlar[no - 1].strip().startswith(">"):
            ekle("TCK128", UYARI, no, m.group(0),
                 "Kişiye yönelik olumsuz nitelendirme ancak gerçek ve somut vakıaya dayanır ve uyuşmazlıkla "
                 "bağlantılıysa cezasızdır (TCK m.128). Değilse çıkar; öyleyse somut vakıayla ve delille yaz.")
    for no, m in _satir_bul(satirlar, _UNVAN):
        ekle("UNVAN", UYARI, no, m.group(0), "Unvan TDK kısaltmasıyla: \"Av.\" (büyük A, küçük v).")
    for no, (desen, oneri) in ((no, g) for no in range(1, len(satirlar) + 1) for g in _GEREKSIZ):
        m = desen.search(satirlar[no - 1])
        if m and not satirlar[no - 1].strip().startswith(">"):
            ekle("GEREKSIZ-KELIME", UYARI, no, m.group(0), oneri)

    # 8a) Yapay zekâ kalıpları
    for no, (desen, oneri) in ((no, g) for no in range(1, len(satirlar) + 1) for g in _YZ_KALIP):
        m = desen.search(satirlar[no - 1])
        if m and not _alinti_mi(satirlar[no - 1]):
            ekle("YZ-KALIP", UYARI, no, m.group(0).strip(), oneri)
    govde = [s for s in satirlar if not s.strip().startswith(("#", ">"))]
    baglac = [m.group(0) for s in govde for m in _YZ_BAGLAC.finditer(s)]
    if len(baglac) >= 3:
        ekle("YZ-BAGLAC", UYARI, 0, ", ".join(baglac[:6]),
             f"{len(baglac)} kalıp bağlaç var (\"bu bağlamda\", \"öte yandan\" …). Cümleleri vakıa sırası "
             "bağlasın; bağlaç gerekiyorsa \"bu itibarla\", \"nitekim\", \"kaldı ki\" gibi hukuk diline ait olanı seç.")
    tire = sum(s.count("—") for s in govde)
    if tire >= 2:
        ekle("YZ-TIRE", UYARI, 0, f"{tire} uzun tire (—)",
             "Uzun tire Türkçe hukuk metninde kullanılmaz, yapay zekâ metninin tipik izidir: virgül, noktalı "
             "virgül, iki nokta ya da yeni cümle kullan.")

    # 9) Kaynaksız içtihat iddiası (aynı paragraf ya da sonraki 3 satırda künye yoksa)
    for no, m in _satir_bul(satirlar, _KAYNAKSIZ):
        pencere = "\n".join(satirlar[no - 1: no + 3])
        if not _KUNYE.search(pencere):
            ekle("KAYNAKSIZ-ICTIHAT", HATA, no, m.group(0),
                 "Künye vermeden \"yerleşik içtihat\" iddiası ciddiye alınmaz: en az bir kararı "
                 "\"Yargıtay X. HD, E. …, K. …, T. …\" biçiminde (araçla doğrulanmış) göster ya da ifadeyi çıkar.")
    for no, m in _satir_bul(satirlar, re.compile(r"\bE\.\s?:?\s?\d{4}\s?/\s?\d+")):
        satir = satirlar[no - 1]
        if not re.search(r"\bK\.\s?:?\s?\d{4}\s?/\s?\d+", satir[m.start():m.start() + 80]):
            ekle("KUNYE-BICIM", UYARI, no, satir[m.start():m.start() + 60],
                 "Künye eksik görünüyor: mahkeme/daire, E., K. ve T. birlikte yazılır.")

    # 10) Vurgu
    for no, satir in enumerate(satirlar, start=1):
        s = satir.strip()
        if not s or s.startswith("#") or etiket_mi(s) or s.startswith(">>"):
            continue
        s = _YER_TUTUCU.sub(" ", s)          # [DAVACI AD SOYAD] gibi yer tutucular sayılmaz
        buyuk = _BUYUK_KELIME.findall(s)
        kelime = re.findall(r"\b\w{2,}\b", s)
        if len(buyuk) >= 5 and len(buyuk) >= 0.6 * max(len(kelime), 1):
            ekle("VURGU-BUYUK-HARF", UYARI, no, s,
                 "Metin içinde büyük harfli cümle okumayı zorlaştırır (büyük harf yalnız başlıkta). "
                 "Gerçekten kritikse kısa bir ifadeyi kalın yap.")
    govde_metni = "\n".join(s for s in satirlar if not s.strip().startswith(("#", ">>")))
    kalin = sum(len(x) for x in re.findall(r"\*\*(.+?)\*\*", govde_metni))
    if govde_metni.strip() and kalin > 0.05 * len(govde_metni) and kalin > 120:
        ekle("VURGU-ASIRI", UYARI, 0, f"kalın oranı %{100 * kalin // max(len(govde_metni), 1)}",
             "Çok şey vurgularsanız hiçbir şey vurgulamış olmazsınız: vurguyu yalnız bir iki kritik ifadeye bırak.")

    # 11) Uzun alıntı
    blok, bas = [], 0
    for no, satir in enumerate(satirlar + [""], start=1):
        if satir.strip().startswith(">") and not satir.strip().startswith(">>"):
            if not blok:
                bas = no
            blok.append(satir)
        elif blok:
            if len(" ".join(blok)) > 1200:
                ekle("ALINTI-UZUN", UYARI, bas, blok[0],
                     "Uzun alıntı okunurluğu düşürür: yalnız ilgili kısmı al, kararın tamamını ek olarak sun.")
            blok = []

    # 12) Yer tutucular
    yer = _YER_TUTUCU.findall(metin)
    if yer:
        ekle("YERTUTUCU", BILGI, 0, ", ".join(sorted(set(yer))[:12]),
             f"{len(yer)} yer tutucu var; teslimdeki \"Eksik bilgiler\" listesiyle eşleştiğinden emin ol.")

    sirali = sorted(bulgular, key=lambda b: ({HATA: 0, UYARI: 1, BILGI: 2}[b.seviye], b.satir))
    hata = sum(b.seviye == HATA for b in sirali)
    uyari = sum(b.seviye == UYARI for b in sirali)
    return {
        "tur": tur_anahtari,
        "gecti": hata == 0,
        "ozet": {"hata": hata, "uyari": uyari, "bilgi": sum(b.seviye == BILGI for b in sirali),
                 "bolumler": sorted(var)},
        "bulgular": [asdict(b) for b in sirali],
        "not": "Hataları düzelt ve yeniden denetle. Uyarıyı gerekçesi varsa bırakabilirsin; "
               "bıraktıklarını avukata teslimde listele.",
    }
