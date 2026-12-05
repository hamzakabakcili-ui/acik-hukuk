"""Dilekçe metnini (sade işaretlemeli) biçim bağımsız bir belge modeline çevirir.

İşaretleme (skill'de anlatılır):
    # İSTANBUL ASLİYE HUKUK MAHKEMESİNE     makam başlığı (ortalı, kalın, 14 punto); birden çok satır olabilir
    ## AÇIKLAMALAR                           bölüm başlığı (ortalı, kalın, 12 punto)
    ### I. Sözleşme ve Edimler               Romen rakamlı ara başlık (sola yaslı, kalın)
    DAVACI          : [DAVACI]               etiketli satır (etiket BÜYÜK HARF, ardından iki nokta)
                      [ADRES]                girintili satır = önceki etiketin değer sütununda devam
    1. Metin...                              numaralı paragraf (vakıalar)
    > "Alıntı..."                            blok alıntı (iki yandan girintili)
    >> Saygılarımla,                         sağ blok (tarih, imza bloğu)
    **kalın**  *italik*                      satır içi vurgu
Boş satır paragraf ayırır; diğer satırlar düz gövde paragrafıdır.

Ölçüler Av. Ufuk Tekin'in önerdiği biçimdir (Times New Roman 12, başlık 14, 1,5 satır,
kenarlar 2,5 cm, sol 3,5 cm). Birim: punto (1/72 inç).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

CM = 72 / 2.54  # 1 cm = 28.3465 punto

YAZI_TIPI = "Times New Roman"
PUNTO = 12
BASLIK_PUNTO = 14
SATIR_ARALIGI = 1.5
KENAR_UST = KENAR_SAG = KENAR_ALT = 2.5 * CM
KENAR_SOL = 3.5 * CM
PARAGRAF_SONRASI = 6.0          # paragraflar arası boşluk (punto)
BASLIK_SONRASI = 30.0           # başlıktan sonra ~2-3 satır
ETIKET_IKI_NOKTA = 5.3 * CM     # ":" sekmesi, en az ("DİLEKÇENİN KONUSU" sığar)
ETIKET_DEGER = 5.8 * CM         # değer sütunu, en az (taşan satırlar buraya hizalanır)
ETIKET_EN_FAZLA = 8.5 * CM      # daha uzun etiket bir sonraki sekmeye taşar
_KALIN_BUYUK_HARF = 8.7         # TNR 12 kalın büyük harfin ortalama genişliği (punto), yaklaşık
NUMARA_GIRINTI = 0.75 * CM
ALINTI_GIRINTI = 1.0 * CM
SAG_BLOK_SOL = 9.0 * CM         # imza/tarih bloğunun başladığı yer
BOLUM_ONCE = 12.0               # "## AÇIKLAMALAR" ve "### I. …" başlıklarından önceki boşluk

# hizalama kodları (UDF ile aynı): 0 sol, 1 orta, 2 sağ, 3 iki yana
SOL, ORTA, SAG, IKI_YANA = 0, 1, 2, 3


@dataclass
class Parca:
    metin: str
    kalin: bool = False
    italik: bool = False


@dataclass
class Paragraf:
    tur: str                      # baslik | bolum | altbaslik | etiket | devam | numarali | ic | govde | alinti | sag
    parcalar: list[Parca] = field(default_factory=list)
    hizalama: int = IKI_YANA
    sol_girinti: float = 0.0
    ilk_satir: float = 0.0        # negatif = asılı girinti
    sag_girinti: float = 0.0
    once: float = 0.0
    sonra: float = PARAGRAF_SONRASI
    sekmeler: tuple[float, ...] = ()
    punto: int = PUNTO
    kaynak_satir: int = 0

    @property
    def metin(self) -> str:
        return "".join(p.metin for p in self.parcalar)


@dataclass
class Belge:
    paragraflar: list[Paragraf]


ETIKET_RE = re.compile(
    r"^(?P<etiket>[A-ZÇĞİÖŞÜÂÎÛ][A-ZÇĞİÖŞÜÂÎÛ0-9 .,'’/()\-]{0,48}?)\s*:\s?(?P<deger>.*)$"
)
NUMARA_RE = re.compile(r"^(?P<no>\d{1,3}[.)]|[a-zçğıöşü][.)]|-|•)\s+(?P<metin>.+)$")
EK_RE = re.compile(r"^EK[\s-]*\d+\s*:", re.I)   # "EK-1: …" ek listesi satırı, etiket değil
VURGU_RE = re.compile(r"(\*\*.+?\*\*|\*[^*\s][^*]*?\*)")


def etiket_mi(satir: str) -> re.Match | None:
    """'DAVACI   : ...' biçimindeki satırı tanır. Etiket en az iki harf ve tümü büyük harf olmalı."""
    m = ETIKET_RE.match(satir.strip())
    if not m or EK_RE.match(satir.strip()):
        return None
    etiket = m.group("etiket").strip()
    harfler = [c for c in etiket if c.isalpha()]
    if len(harfler) < 2 or any(c.islower() for c in harfler):
        return None
    return m


def satir_ici(metin: str) -> list[Parca]:
    parcalar: list[Parca] = []
    for parca in VURGU_RE.split(metin):
        if not parca:
            continue
        if parca.startswith("**") and parca.endswith("**") and len(parca) > 4:
            parcalar.append(Parca(parca[2:-2], kalin=True))
        elif parca.startswith("*") and parca.endswith("*") and len(parca) > 2:
            parcalar.append(Parca(parca[1:-1], italik=True))
        else:
            parcalar.append(Parca(parca))
    return parcalar or [Parca("")]


def _birlestir(onceki: Paragraf, ek: str) -> None:
    """Aynı paragrafın alt satırını (yumuşak satır sonu) önceki paragrafa ekler."""
    onceki.parcalar.append(Parca(" "))
    onceki.parcalar.extend(satir_ici(ek.strip()))


def _bos_bolum_etiketi(paragraflar: list[Paragraf]) -> bool:
    """Son etiket 'AÇIKLAMALAR :' gibi değersiz bir bölüm başlığıysa girintili satır gövdedir."""
    for p in reversed(paragraflar):
        if p.tur == "etiket":
            return len(p.parcalar) <= 2
        if p.tur != "devam":
            return False
    return False


def _ust_madde_var(paragraflar: list[Paragraf]) -> bool:
    """Son başlık/etiket/gövdeden beri rakamla numaralanmış bir vakıa var mı?"""
    for p in reversed(paragraflar):
        if p.tur == "numarali" and p.parcalar[0].metin[:1].isdigit():
            return True
        if p.tur not in ("numarali", "ic"):
            return False
    return False


def ayristir(metin: str) -> Belge:
    satirlar = metin.replace("\r\n", "\n").replace("\r", "\n").replace("\t", "    ").split("\n")
    paragraflar: list[Paragraf] = []
    acik: Paragraf | None = None  # yumuşak satır sonuyla devam edebilecek paragraf

    for no, ham in enumerate(satirlar, start=1):
        satir = ham.rstrip()
        yalin = satir.strip()

        if not yalin:
            acik = None
            continue

        if yalin.startswith("### "):
            paragraflar.append(Paragraf(
                "altbaslik", [Parca(pc.metin, kalin=True, italik=pc.italik) for pc in satir_ici(yalin[4:].strip())],
                hizalama=SOL, once=BOLUM_ONCE, sonra=PARAGRAF_SONRASI, kaynak_satir=no))
            acik = None
            continue

        if yalin.startswith("## "):
            paragraflar.append(Paragraf(
                "bolum", [Parca(yalin[3:].strip(), kalin=True)], hizalama=ORTA, once=BOLUM_ONCE,
                sonra=PARAGRAF_SONRASI, kaynak_satir=no))
            acik = None
            continue

        if yalin.startswith("# ") or yalin == "#":
            baslik = yalin[1:].strip()
            onceki_baslik = paragraflar and paragraflar[-1].tur == "baslik"
            if onceki_baslik:
                paragraflar[-1].sonra = 0.0
            paragraflar.append(Paragraf(
                "baslik", [Parca(baslik, kalin=True)], hizalama=ORTA, sonra=BASLIK_SONRASI,
                punto=BASLIK_PUNTO, kaynak_satir=no))
            acik = None
            continue

        if yalin.startswith(">>"):
            paragraflar.append(Paragraf(
                "sag", satir_ici(yalin[2:].strip()), hizalama=ORTA, sol_girinti=SAG_BLOK_SOL,
                sonra=0.0, kaynak_satir=no))
            acik = None
            continue

        if yalin.startswith(">"):
            icerik = yalin[1:].strip()
            if acik is not None and acik.tur == "alinti":
                _birlestir(acik, icerik)
            else:
                acik = Paragraf("alinti", satir_ici(icerik), sol_girinti=ALINTI_GIRINTI,
                                sag_girinti=ALINTI_GIRINTI, kaynak_satir=no)
                paragraflar.append(acik)
            continue

        girintili = satir[:1].isspace()
        m_etiket = None if girintili else etiket_mi(yalin)
        if m_etiket:
            etiket = m_etiket.group("etiket").strip()
            deger = m_etiket.group("deger").strip()
            parcalar = [Parca(etiket, kalin=True), Parca("\t:\t")] + (satir_ici(deger) if deger else [])
            acik = Paragraf("etiket", parcalar, hizalama=SOL, sol_girinti=ETIKET_DEGER,
                            ilk_satir=-ETIKET_DEGER, sekmeler=(ETIKET_IKI_NOKTA, ETIKET_DEGER),
                            sonra=PARAGRAF_SONRASI / 2, kaynak_satir=no)
            paragraflar.append(acik)
            continue

        if girintili and paragraflar and paragraflar[-1].tur in ("etiket", "devam") \
                and not _bos_bolum_etiketi(paragraflar):
            acik = Paragraf("devam", satir_ici(yalin), hizalama=SOL, sol_girinti=ETIKET_DEGER,
                            sonra=PARAGRAF_SONRASI / 2, kaynak_satir=no)
            paragraflar.append(acik)
            continue

        if girintili and paragraflar and paragraflar[-1].tur in ("numarali", "ic"):
            # numaralı vakıanın altındaki girintili satır: aynı vakıanın yeni paragrafı
            acik = Paragraf("ic", satir_ici(yalin), sol_girinti=paragraflar[-1].sol_girinti, kaynak_satir=no)
            paragraflar.append(acik)
            continue

        m_no = NUMARA_RE.match(yalin)
        if m_no:
            isaret = m_no.group("no")
            rakam = isaret[0].isdigit()
            # a) b) ya da "-" maddesi, numaralı bir vakıanın altındaysa bir kademe içeri girer
            sol = NUMARA_GIRINTI * (1 if rakam or not _ust_madde_var(paragraflar) else 2)
            acik = Paragraf("numarali", [Parca(isaret + "\t", kalin=rakam)] + satir_ici(m_no.group("metin")),
                            sol_girinti=sol, ilk_satir=-NUMARA_GIRINTI,
                            sekmeler=(sol,), kaynak_satir=no)
            paragraflar.append(acik)
            continue

        if acik is not None and acik.tur in ("govde", "numarali", "devam", "ic") \
                and not EK_RE.match(yalin):
            _birlestir(acik, yalin)
            continue

        acik = Paragraf("govde", satir_ici(yalin), kaynak_satir=no)
        paragraflar.append(acik)

    # iki nokta sütunu en uzun etikete göre (ör. "İSTİNAF EDEN DAVALI")
    etiketler = [p.parcalar[0].metin for p in paragraflar if p.tur == "etiket"]
    if etiketler:
        gerekli = max(len(e) for e in etiketler) * _KALIN_BUYUK_HARF + 12
        iki_nokta = round(min(max(ETIKET_IKI_NOKTA, gerekli), ETIKET_EN_FAZLA), 1)
        deger = round(iki_nokta + (ETIKET_DEGER - ETIKET_IKI_NOKTA), 1)
        for p in paragraflar:
            if p.tur == "etiket":
                p.sekmeler, p.sol_girinti, p.ilk_satir = (iki_nokta, deger), deger, -deger
            elif p.tur == "devam":
                p.sol_girinti = deger

    # etiket bloğunun son satırından sonra biraz nefes
    for i, p in enumerate(paragraflar[:-1]):
        if p.tur in ("etiket", "devam") and paragraflar[i + 1].tur not in ("etiket", "devam"):
            p.sonra = PARAGRAF_SONRASI * 2
        if p.tur == "sag" and paragraflar[i + 1].tur != "sag":
            p.sonra = PARAGRAF_SONRASI * 2
    return Belge(paragraflar)
