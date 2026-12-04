"""Bedesten (Adalet Bakanlığı, mevzuat.adalet.gov.tr) üzerinden tüm karar türleri.

Aynı resmî servis Yargıtay'ın yanında Danıştay, Bölge Adliye (istinaf hukuk), ilk derece
hukuk, kanun yararına bozma ve Uyuşmazlık Mahkemesi kararlarını da verir (Aralık 2026'da
denendi). karararama.danistay.gov.tr ve emsal.uyap.gov.tr otomatik istekleri bot
korumasıyla reddettiği için bu kaynaklar buradan alınır; tarayıcı taklidi yapılmaz.

İstekler turk_hukuku_ictihat.ortak.istek kapısından geçer: kendini tanıtan User-Agent,
aynı siteye saniyede en çok bir istek, captcha/erişim sınırında sert durma, yineleme yok.

Servis filtreleri: birimAdi (daire; tam ad, ör. "3. Hukuk Dairesi"), kararTarihiStart /
kararTarihiEnd (ISO), sortFields=["KARAR_TARIHI"] + sortDirection ("desc" en yeni önce).
"""
from __future__ import annotations

import base64
import calendar
import re
import threading
import time
from collections import deque
from datetime import date

import httpx

from turk_hukuku_ictihat import ortak
from turk_hukuku_ictihat.ortak import ve_sorgusu
from turk_hukuku_ictihat.yargitay import _metne_cevir

_BASE = "https://bedesten.adalet.gov.tr/emsal-karar"
_SAYFA = "https://mevzuat.adalet.gov.tr/ictihat"
_RESMI = "https://mevzuat.adalet.gov.tr"
_AD = "Bedesten (UYAP Mevzuat ve İçtihat)"
_HEADERS = {"Accept": "application/json", "Content-Type": "application/json; charset=UTF-8"}
_TIMEOUT = httpx.Timeout(30.0, connect=10.0)

# mahkeme anahtarı -> (Bedesten itemType, okunur ad)
TURLER: dict[str, tuple[str, str]] = {
    "yargitay": ("YARGITAYKARARI", "Yargıtay"),
    "danistay": ("DANISTAYKARAR", "Danıştay"),
    "bam": ("ISTINAFHUKUK", "Bölge Adliye Mahkemesi (istinaf hukuk)"),
    "ilk_derece": ("YERELHUKUK", "İlk derece hukuk mahkemesi"),
    "kyb": ("KYB", "Yargıtay kanun yararına bozma"),
    "uyusmazlik": ("UYUSMAZLIK", "Uyuşmazlık Mahkemesi"),
}

_KESINLESME = {"KESİNLEŞTİ", "KESİNLEŞMEDİ", "KESINLESTI", "KESINLESMEDI"}

_TR = str.maketrans("ışğüöçâîû", "isguocaiu")


def sade(s: str) -> str:
    """Türkçe harfleri ASCII küçük harfe indirger ('İSTİNAF' -> 'istinaf')."""
    return (s or "").replace("İ", "i").replace("I", "ı").lower().replace("̇", "").translate(_TR)


# --- Girdi normalleştirme -----------------------------------------------------------

def daire_adi(daire: str | None, mahkeme: str) -> str | None:
    """Kısaltmaları servisin tam daire adına çevirir: '3. HD' -> '3. Hukuk Dairesi'.

    Yargıtay: '3 HD', '3. hukuk', '12 CD', 'HGK', 'CGK'. Danıştay: '6', '6. D', 'İDDK',
    'VDDK'. BAM: 'İstanbul BAM 16. HD' -> 'İstanbul Bölge Adliye Mahkemesi 16. Hukuk Dairesi'.
    Tanınmayan değer olduğu gibi gönderilir (servis tam eşleşme ister).
    """
    if not daire or not daire.strip():
        return None
    ham = " ".join(daire.strip().split())
    s = sade(ham).replace(".", " ")
    s = " ".join(s.split())
    kisa = {"hgk": "Hukuk Genel Kurulu", "cgk": "Ceza Genel Kurulu",
            "hukuk genel kurulu": "Hukuk Genel Kurulu", "ceza genel kurulu": "Ceza Genel Kurulu",
            "iddk": "İdare Dava Daireleri Kurulu", "idare dava daireleri kurulu": "İdare Dava Daireleri Kurulu",
            "idari dava daireleri kurulu": "İdare Dava Daireleri Kurulu",
            "vddk": "Vergi Dava Daireleri Kurulu", "vergi dava daireleri kurulu": "Vergi Dava Daireleri Kurulu"}
    if s in kisa:
        return kisa[s]
    m = re.fullmatch(r"(\d{1,2}) ?(hd|h d|hukuk|hukuk dairesi|cd|c d|ceza|ceza dairesi|d|daire)?", s)
    if m:
        no, tur = m.group(1), (m.group(2) or "")
        if tur.startswith("h"):
            return f"{no}. Hukuk Dairesi"
        if tur.startswith("c"):
            return f"{no}. Ceza Dairesi"
        if mahkeme == "danistay" or tur.startswith("d"):
            return f"{no}. Daire"
        raise ValueError(f"'{daire}': Hukuk mu Ceza dairesi mi? Ör. '{no}. Hukuk Dairesi' ya da '{no} CD'.")
    m = re.fullmatch(r"(.+?) (?:bam|bolge adliye(?: mahkemesi)?) (\d{1,2}) ?(hd|h d|hukuk(?: dairesi)?|cd|c d|ceza(?: dairesi)?)", s)
    if m:
        il = ham.split()[0] if len(m.group(1).split()) == 1 else " ".join(ham.split()[: len(m.group(1).split())])
        tur = "Hukuk Dairesi" if m.group(3).startswith("h") else "Ceza Dairesi"
        return f"{il} Bölge Adliye Mahkemesi {m.group(2)}. {tur}"
    return ham


def tarih_iso(t: str | None, son: bool = False) -> str | None:
    """'2024', '2024-03', '2024-03-15' ya da '15.03.2024' -> ISO zaman damgası."""
    if not t or not str(t).strip():
        return None
    t = str(t).strip()
    try:
        if re.fullmatch(r"\d{4}", t):
            g = date(int(t), 12, 31) if son else date(int(t), 1, 1)
        elif re.fullmatch(r"\d{4}-\d{1,2}", t):
            y, a = map(int, t.split("-"))
            g = date(y, a, calendar.monthrange(y, a)[1] if son else 1)
        elif re.fullmatch(r"\d{4}-\d{1,2}-\d{1,2}", t):
            g = date(*map(int, t.split("-")))
        elif re.fullmatch(r"\d{1,2}\.\d{1,2}\.\d{4}", t):
            gun, ay, yil = map(int, t.split("."))
            g = date(yil, ay, gun)
        else:
            raise ValueError
    except ValueError:
        raise ValueError(f"Tarih anlaşılamadı: '{t}'. Ör. '2024', '2024-03-15' ya da '15.03.2024'.") from None
    return f"{g.isoformat()}T23:59:59.999Z" if son else f"{g.isoformat()}T00:00:00.000Z"


# --- Hız sınırı ---------------------------------------------------------------------
# Aralık 2026 ölçümü: Bedesten ~6 isteklik ani yüke izin veriyor, sonra kabaca 20 sn'de 6
# istek; aşılınca 429 + Retry-After (14-18 sn). Sunucuyu yormamak için kendimiz kayan
# pencereyle sınırlıyoruz ve 429'da sunucunun söylediği süre kadar bekleyip YALNIZ BİR KEZ
# yeniden deniyoruz (Retry-After bunun için vardır; uzun durmalarda denemeyiz).

PENCERE_SN = 20.0
PENCERE_ISTEK = 5
AZAMI_BEKLEME = 25  # sn; daha uzun Retry-After'da beklemeden hata döner

_zamanlar: deque[float] = deque()
_sinir_kilidi = threading.Lock()


def _sira_bekle() -> None:
    with _sinir_kilidi:
        while True:
            simdi = time.monotonic()
            while _zamanlar and simdi - _zamanlar[0] > PENCERE_SN:
                _zamanlar.popleft()
            if len(_zamanlar) < PENCERE_ISTEK:
                _zamanlar.append(simdi)
                return
            time.sleep(PENCERE_SN - (simdi - _zamanlar[0]) + 0.2)


def _sinir_sonrasi_kapiyi_ac() -> None:
    """ortak.istek kapısı 429'dan sonra siteyi kilitler; bekleme bitince kilidi temizler."""
    kapi = ortak._kapi("bedesten.adalet.gov.tr")
    kapi.durma_bitis = 0.0


# --- Servis çağrıları --------------------------------------------------------------

def _post(uc: str, veri: dict, sayfali: bool = False) -> dict:
    govde: dict = {"data": veri}
    if sayfali:
        govde["paging"] = True
    for deneme in (1, 2):
        _sira_bekle()
        try:
            cevap = ortak.json_istek("POST", f"{_BASE}/{uc}", kaynak=_AD, site=_RESMI,
                                     json=govde, headers=_HEADERS, timeout=_TIMEOUT)
            break
        except ortak.ErisimDurdu as hata:
            bekleme = float(getattr(hata, "bekleme", 0) or 0)
            if deneme == 2 or "erişim sınırı" not in str(hata) or not 0 < bekleme <= AZAMI_BEKLEME:
                raise
            time.sleep(bekleme + 0.5)
            _sinir_sonrasi_kapiyi_ac()
    meta = cevap.get("metadata") or {}
    if meta.get("FMTY") == "ERROR":
        raise LookupError(meta.get("FMTE", "Bedesten hatası"))
    return cevap.get("data") or {}


def _mahkeme_adi(tur: str, birim: str) -> str:
    birim = (birim or "").strip()
    if tur in ("yargitay", "kyb"):
        return birim if sade(birim).startswith("yargitay") else f"Yargıtay {birim}".strip()
    if tur == "danistay":
        return birim if sade(birim).startswith("danistay") else f"Danıştay {birim}".strip()
    if tur == "uyusmazlik":
        return f"Uyuşmazlık Mahkemesi {birim}".strip()
    return birim  # BAM ve ilk derece: birimAdi zaten tam mahkeme adı


def _sonuc(tur: str, k: dict) -> dict:
    kid = str(k.get("documentId", ""))
    mahkeme = _mahkeme_adi(tur, k.get("birimAdi"))
    esas, karar, tarih = (k.get("esasNo") or ""), (k.get("kararNo") or ""), (k.get("kararTarihiStr") or "")
    atif = f"{mahkeme}, E.{esas} K.{karar}, T.{tarih}"
    if tur == "kyb":
        atif += " (kanun yararına bozma)"
    s = {"id": kid, "mahkeme": mahkeme, "esas_no": esas, "karar_no": karar,
         "karar_tarihi": tarih, "atif": atif, "kaynak": f"{_SAYFA}/{kid}"}
    durum = (k.get("kesinlesmeDurumu") or "").strip()
    if durum:
        # Danıştay ve KYB kayıtlarında bu alan kararın konu başlıklarını taşır
        if durum.upper() in _KESINLESME:
            s["kesinlesme"] = durum
        else:
            s["konu"] = durum[:300]
    return s


_arama_onbellegi = ortak.KararOnbellegi(kapasite=128)


def ara(ifade: str, tur: str, adet: int = 10, sayfa: int = 1, daire: str | None = None,
        tarih_baslangic: str | None = None, tarih_bitis: str | None = None,
        siralama: str = "ilgili") -> dict:
    anahtar = (ifade, tur, adet, sayfa, daire, tarih_baslangic, tarih_bitis, siralama)
    onceki = _arama_onbellegi.al(anahtar)
    if onceki is not None:
        return dict(onceki)
    sonuc = _ara(ifade, tur, adet, sayfa, daire, tarih_baslangic, tarih_bitis, siralama)
    if not sonuc["toplam"]:
        genis = _tek_ifadeye_indir(ifade)
        if genis:
            # Servis (özellikle Danıştay) birden çok tırnaklı ifadede bazen 0 döndürüyor
            # (Aralık 2026'da gözlendi); en uzun ifadeyi tırnakta bırakıp bir kez deniyoruz.
            ikinci = _ara(genis, tur, adet, sayfa, daire, tarih_baslangic, tarih_bitis, siralama)
            if ikinci["toplam"]:
                ikinci["ifade"] = ifade
                ikinci["sorgu_genisletildi"] = (f"'{ifade}' 0 sonuç verdi; '{genis}' ile arandı "
                                               "(yalnız en uzun ifade tırnakta).")
                sonuc = ikinci
    if not sonuc["toplam"] and "ipucu" not in sonuc:
        sonuc["ipucu"] = ("Sonuç yok. Daha az sözcük deneyin, tırnakları kaldırın ya da eş anlamlı "
                          "terim kullanın (ör. 'savunma alınmadan' yerine savunma).")
    _arama_onbellegi.koy(anahtar, sonuc)
    return sonuc


def _tek_ifadeye_indir(ifade: str) -> str | None:
    """Birden çok tırnaklı ifade varsa yalnız en uzununu tırnakta bırakır."""
    ifadeler = re.findall(r'"([^"]+)"', ifade or "")
    if len(ifadeler) < 2:
        return None
    en_uzun = max(ifadeler, key=len)
    kalan = re.sub(r'"([^"]+)"', lambda m: m.group(0) if m.group(1) == en_uzun else m.group(1), ifade, count=0)
    # en uzun ifade birden çok kez geçiyorsa yalnız ilkini tırnakta tut
    return kalan


def _ara(ifade: str, tur: str, adet: int, sayfa: int, daire: str | None,
         tarih_baslangic: str | None, tarih_bitis: str | None, siralama: str) -> dict:
    if tur not in TURLER:
        raise ValueError(f"Bilinmeyen karar türü: {tur}")
    item, ad = TURLER[tur]
    adet = max(1, min(int(adet), 50))
    sayfa = max(1, int(sayfa))
    veri: dict = {"phrase": ve_sorgusu(ifade), "itemTypeList": [item],
                  "pageSize": adet, "pageNumber": sayfa}
    birim = daire_adi(daire, tur)
    if birim:
        veri["birimAdi"] = birim
    bas, son = tarih_iso(tarih_baslangic), tarih_iso(tarih_bitis, son=True)
    if bas:
        veri["kararTarihiStart"] = bas
    if son:
        veri["kararTarihiEnd"] = son
    if sade(siralama).startswith(("yeni", "tarih", "desc")):
        veri["sortFields"], veri["sortDirection"] = ["KARAR_TARIHI"], "desc"
    elif sade(siralama).startswith(("eski", "asc")):
        veri["sortFields"], veri["sortDirection"] = ["KARAR_TARIHI"], "asc"
    cevap = _post("searchDocuments", veri, sayfali=True)
    sonuclar = [_sonuc(tur, k) for k in cevap.get("emsalKararList") or []]
    out = {"ifade": ifade, "kaynak_turu": ad, "sayfa": sayfa,
           "toplam": cevap.get("total", 0), "sonuclar": sonuclar}
    if birim:
        out["daire"] = birim
        if not sonuclar:
            out["ipucu"] = (f"'{birim}' adıyla sonuç yok. Daire adı servisteki tam adla eşleşmeli "
                            "(ör. '3. Hukuk Dairesi', '6. Daire', 'İstanbul Bölge Adliye Mahkemesi "
                            "16. Hukuk Dairesi'); daire filtresiz deneyin.")
    return out


def karar(karar_id: str) -> dict:
    """Herhangi bir Bedesten kararının tam metni (Yargıtay, Danıştay, BAM, ...)."""
    verilen = str(karar_id).strip()
    belge = verilen.split(":", 1)[1] if ":" in verilen else verilen
    if not belge.isdigit():
        raise LookupError(f"Geçersiz karar id'si: {verilen}. id'yi ictihat_ara sonucundan alın.")
    veri = _post("getDocumentContent", {"documentId": belge})
    kaynak = f"{_SAYFA}/{belge}"
    icerik = veri.get("content")
    if not icerik:
        raise LookupError(f"id={verilen} için karar metni bulunamadı; id'yi ictihat_ara sonucundan alın.")
    mime = veri.get("mimeType") or "text/html"
    ham = base64.b64decode(icerik)
    if "pdf" in mime:
        try:
            import io

            from pypdf import PdfReader
            metin = "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(ham)).pages).strip()
        except Exception:  # noqa: BLE001
            metin = ""
        if not metin:
            return {"id": verilen, "kaynak": kaynak, "uzunluk": 0, "metin": None,
                    "uyari": "Karar PDF olarak geldi ve metni çıkarılamadı; kaynak bağlantısından okuyun."}
    elif "html" in mime or "text" in mime:
        metin = _metne_cevir(ham.decode("utf-8", "replace"))
    else:
        return {"id": verilen, "kaynak": kaynak, "uzunluk": 0, "metin": None,
                "uyari": f"Karar metni {mime} biçiminde; kaynak bağlantısından okuyun."}
    return {"id": verilen, "kaynak": kaynak, "uzunluk": len(metin), "metin": metin}
