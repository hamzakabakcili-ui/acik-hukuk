"""Kanun dışı mevzuat: yönetmelik, tebliğ, Cumhurbaşkanlığı kararnamesi, KHK, tüzük...

mevzuat.gov.tr arama uç noktası MevzuatTur verilmezse tüm türlerde arar (Aralık 2026'da
denendi). Kanunların PDF'i turk_hukuku_mevzuat ile alınır; diğer türlerde PDF adresi türe göre
değiştiği için sitenin kendi HTML görünümü (MevzuatFihristDetayIframe) kullanılır — bu görünüm
bütün türlerde çalışıyor ve PDF'den temiz metin veriyor.

Tür kodları (mevzuat_id = <tür>.<tertip>.<no>):
  1 Kanun · 2 Tüzük · 3 Yönetmelik (CB/BKK) · 4 KHK · 7 Kurum ve kuruluş yönetmeliği
  8 Üniversite yönetmeliği · 9 Tebliğ · 19 CB kararnamesi · 20 CB kararı
  21 CB yönetmeliği · 22 CB genelgesi
"""
from __future__ import annotations

import base64
import re

from turk_hukuku_ictihat.yargitay import _metne_cevir
from turk_hukuku_mevzuat import mevzuat, ortak

TURLER: dict[str, int | None] = {
    "hepsi": None, "kanun": 1, "tuzuk": 2, "yonetmelik": 3, "khk": 4,
    "kurum_yonetmeligi": 7, "universite_yonetmeligi": 8, "teblig": 9,
    "cbk": 19, "cb_karari": 20, "cb_yonetmeligi": 21, "cb_genelgesi": 22,
}
TUR_ADI = {1: "Kanun", 2: "Tüzük", 3: "Yönetmelik", 4: "Kanun Hükmünde Kararname",
           7: "Kurum ve Kuruluş Yönetmeliği", 8: "Üniversite Yönetmeliği", 9: "Tebliğ",
           19: "Cumhurbaşkanlığı Kararnamesi", 20: "Cumhurbaşkanı Kararı",
           21: "Cumhurbaşkanlığı Yönetmeliği", 22: "Cumhurbaşkanlığı Genelgesi"}

_IFRAME = "https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe"
_SAYFA = "https://www.mevzuat.gov.tr/mevzuat"
_ID = re.compile(r"^\s*(\d{1,2})\.(\d)\.(\d+)\s*$")
_CACHE: dict[str, dict] = {}


def kimlik_mi(s: str) -> tuple[int, int, str] | None:
    m = _ID.match(str(s or ""))
    return (int(m.group(1)), int(m.group(2)), m.group(3)) if m else None


def sayfa_adresi(tur: int, tertip: int, no: str) -> str:
    return f"{_SAYFA}?MevzuatNo={no}&MevzuatTur={tur}&MevzuatTertip={tertip}"


def ara(ifade: str, tur: str = "hepsi", nerede: str = "Baslik", adet: int = 10) -> dict:
    tur_kodu = TURLER.get((tur or "hepsi").strip().lower(), "yok")
    if tur_kodu == "yok":
        raise ValueError(f"tur şunlardan biri olmalı: {', '.join(TURLER)}")
    nerede = nerede if nerede in ("Baslik", "Icerik", "Tumu") else "Baslik"
    adet = max(1, min(int(adet), 50))
    b64 = base64.b64encode(ifade.encode("utf-8")).decode()
    kolon = {"data": None, "name": "", "searchable": True, "orderable": False,
             "search": {"value": "", "regex": False}}
    parametre = {"AranacakIfade": b64, "AranacakYer": nerede, "TamCumle": False, "GenelArama": True}
    if tur_kodu is not None:
        parametre["MevzuatTur"] = tur_kodu
    govde = {"draw": 1, "columns": [kolon, kolon, kolon], "order": [], "start": 0, "length": adet,
             "search": {"value": "", "regex": False}, "parameters": parametre}
    veri = ortak.json_al("POST", mevzuat._ARAMA, json=govde, timeout=mevzuat._TIMEOUT, verify=mevzuat._SSL)
    sonuclar = []
    for x in veri.get("data") or []:
        t, tertip, no = x.get("mevzuatTur"), x.get("mevzuatTertip"), str(x.get("mevzuatNo", "")).strip()
        mid = f"{t}.{tertip}.{no}"
        sonuclar.append({
            "ad": re.sub(r"<[^>]+>", "", x.get("mevAdi", "")).strip(),
            "tur": x.get("mevzuatTurEnumString") or TUR_ADI.get(t),
            "no": no,
            "mevzuat_id": mid,
            "resmi_gazete": x.get("resmiGazeteTarihi"),
            "kabul_tarihi": x.get("kabulTarih"),
            "kaynak": sayfa_adresi(t, tertip, no),
        })
    return {"ifade": ifade, "tur": tur, "nerede": nerede,
            "toplam": veri.get("recordsTotal", 0), "sonuclar": sonuclar}


def tam_metin(mevzuat_id: str) -> dict:
    """Kanun dışı mevzuatın güncel metni (HTML görünümünden)."""
    k = kimlik_mi(mevzuat_id)
    if not k:
        raise ValueError(f"Geçersiz mevzuat_id: {mevzuat_id} (ör. 7.5.47398). mevzuat_ara ile bulun.")
    tur, tertip, no = k
    mid = f"{tur}.{tertip}.{no}"
    if mid not in _CACHE:
        url = f"{_IFRAME}?MevzuatTur={tur}&MevzuatNo={no}&MevzuatTertip={tertip}"
        r = ortak.istek("GET", url, timeout=mevzuat._TIMEOUT, verify=mevzuat._SSL)
        if not r.is_success:
            raise ortak.durum_hatasi(r)
        # HTML'de ham satır sonu anlamsızdır (Word çıktısı cümle ortasında satır kırar);
        # yalnız <p>/<br> gibi etiketler satır başı yaratmalı
        ham = re.sub(r"\s*\r?\n\s*", " ", r.text)
        metin = _metne_cevir(ham)
        metin = re.sub(r"[ \t]*\n[ \t]*", "\n", metin)
        metin = re.sub(r"\n{3,}", "\n\n", metin).strip()
        if len(metin) < 200 or not re.search(r"(?i)madde", metin):
            raise LookupError(f"{mid} için metin bulunamadı; kimliği mevzuat_ara ile doğrulayın. "
                              f"Kaynak: {sayfa_adresi(tur, tertip, no)}")
        baslik = next((s.strip() for s in metin.split("\n")
                       if re.search(r"(YÖNETMELİ|KARARNAME|TEBLİĞ|TÜZÜ|GENELGE|KARAR|KANUN)", s)), mid)
        _CACHE[mid] = {"mevzuat": baslik[:200], "tur": TUR_ADI.get(tur, str(tur)), "mevzuat_id": mid,
                       "kaynak": sayfa_adresi(tur, tertip, no), "uzunluk": len(metin), "metin": metin}
    return dict(_CACHE[mid])


def madde(mevzuat_id: str, madde_no: int | str) -> dict:
    etiket = mevzuat.madde_etiketi(madde_no)
    tm = tam_metin(mevzuat_id)
    # HTML görünümünde madde başı bazen satır içinde kalır; satır başı şartını gevşetiyoruz
    metin = re.sub(r"(?<!\n)((?:(?:GEÇİCİ|Geçici|EK|Ek)\s+)?MADDE\s+\d+(?:\s*/\s*[A-ZÇĞİÖŞÜa-zçğıöşü])?\s*[-–])",
                   r"\n\1", tm["metin"])
    m = mevzuat._madde_ayikla(metin, madde_no)
    mulga = mevzuat.mulga_bilgisi(m)
    atif = f"{tm['mevzuat']} {etiket}"
    if not m:
        uyari = f"{etiket} bulunamadı (numara yanlış ya da mülga olabilir). Kaynak: {tm['kaynak']}"
    else:
        uyari = mevzuat.gecis_uyarisi(atif, mulga) if mulga else None
    return {"mevzuat": tm["mevzuat"], "tur": tm["tur"], "madde_no": madde_no,
            "mevzuat_id": tm["mevzuat_id"], "kaynak": tm["kaynak"], "metin": m,
            "atif": f"{atif} (kaynak: {tm['kaynak']})", "mulga": mulga, "uyari": uyari}
