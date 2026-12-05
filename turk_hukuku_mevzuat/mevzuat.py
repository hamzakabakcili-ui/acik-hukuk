"""mevzuat.gov.tr istemcisi: resmî güncel tam metni çeker, madde ayıklar.

Veri kaynağı: https://www.mevzuat.gov.tr/MevzuatMetin/<id>.pdf (Cumhurbaşkanlığı
Mevzuat Bilgi Sistemi). Tam metin PDF olarak alınır, metne dönüştürülür ve istenen
madde regex ile ayıklanır. Çekilen metin süreç boyunca önbellekte tutulur.

Bütün istekler ortak.py kapısından geçer: kendini tanıtan User-Agent (tarayıcı taklidi
yok), site başına sıra (aynı anda tek istek, aralarında en az 1 sn) ve sert durma (403,
429, captcha, beklenen PDF ya da JSON yerine HTML: yeniden denenmez). Diğer HTTP ve ağ
hataları kısa bir Türkçe hata verir.
"""
from __future__ import annotations

import base64
import io
import re
import ssl
from importlib.resources import files

import certifi
import httpx
from pypdf import PdfReader

from . import ortak, registry

_BASE = "https://www.mevzuat.gov.tr/MevzuatMetin"
_ARAMA = "https://www.mevzuat.gov.tr/anasayfa/MevzuatDatatable"

# bağlantı 10 sn, okuma/yazma 30 sn: asılı kalan istek sunucuyu uzun süre meşgul etmesin
_TIMEOUT = httpx.Timeout(30.0, connect=10.0)


def _ssl_baglami() -> ssl.SSLContext:
    """mevzuat.gov.tr, TLS zincirinde ara sertifikayı (GeoTrust TLS RSA CA G1)
    göndermiyor; tarayıcılar eksik halkayı kendileri indirir, Python indirmez.
    Doğrulama kapatılmaz: certifi köklerine resmî DigiCert ara sertifikası eklenir."""
    ctx = ssl.create_default_context(cafile=certifi.where())
    ctx.load_verify_locations(cadata=files("turk_hukuku_mevzuat").joinpath(
        "certs/geotrust-tls-rsa-ca-g1.pem").read_text())
    return ctx


_SSL = _ssl_baglami()

# basit süreç-içi önbellek: mevzuat_id -> tam metin
_CACHE: dict[str, str] = {}

# mevzuat.gov.tr arama uç noktasının kabul ettiği "nerede" değerleri
_NEREDE = {"Baslik", "Icerik", "Tumu"}


def _pdf_to_text(data: bytes) -> str:
    reader = PdfReader(io.BytesIO(data))
    return "\n".join((p.extract_text() or "") for p in reader.pages)


def tam_metin(kanun: str) -> dict:
    """Kanunun resmî güncel tam metnini döndürür.

    Dönen: {kanun, mevzuat_id, kaynak, uzunluk, metin}
    """
    mevzuat_id, ad, _ = registry.cozumle(kanun)
    kaynak = f"{_BASE}/{mevzuat_id}.pdf"
    if mevzuat_id not in _CACHE:
        veri = ortak.pdf_al(kaynak, timeout=_TIMEOUT, verify=_SSL)
        if veri is None:
            raise LookupError(
                f"{ad} ({mevzuat_id}) için resmî metin bulunamadı (sitede bu kimlikte metin "
                f"yok). Kimlik yanlış olabilir; mevzuat_ara ile kanunu bulup dönen "
                f"mevzuat_id'yi deneyin (ör. 1.5.6098)."
            )
        _CACHE[mevzuat_id] = _pdf_to_text(veri)
    metin = _CACHE[mevzuat_id]
    return {"kanun": ad, "mevzuat_id": mevzuat_id, "kaynak": kaynak,
            "uzunluk": len(metin), "metin": metin}


_HARF = "A-Za-zÇĞİÖŞÜçğıöşü"
_BASLIK = rf"(?:(?:GEÇİCİ|Geçici|EK|Ek)\s+)?(?:MADDE|Madde)\s*0*\d+(?:\s*/\s*[{_HARF}])?\s*[-–]"


def madde_numarasi(no: int | str) -> tuple[str, int, str]:
    """Madde numarasını (tür, sayı, harf) olarak çözer.

    Kabul edilenler: 344, "344", "5/A", "5/a", "geçici 1", "G.1", "ek 2", "Ek Madde 2".
    tür: "" (asıl madde), "gecici" ya da "ek".
    """
    s = str(no).strip()
    m = re.fullmatch(
        rf"(?i)(?:(geçici|gecici|g|ek)\s*\.?\s*)?(?:madde\s*|m\s*\.\s*)?0*(\d+)\s*(?:/\s*([{_HARF}]))?",
        s,
    )
    if not m:
        raise ValueError(f"Madde numarası anlaşılamadı: {no!r}. Örnek: 344, \"5/A\", \"geçici 1\", \"ek 2\".")
    on = (m.group(1) or "").lower()
    tur = "gecici" if on in ("geçici", "gecici", "g") else ("ek" if on == "ek" else "")
    return tur, int(m.group(2)), (m.group(3) or "").upper()


def madde_etiketi(no: int | str) -> str:
    tur, sayi, harf = madde_numarasi(no)
    govde = f"{sayi}/{harf}" if harf else str(sayi)
    return {"gecici": f"geçici m.{govde}", "ek": f"ek m.{govde}"}.get(tur, f"m.{govde}")


def _madde_ayikla(metin: str, no: int | str) -> str | None:
    tur, sayi, harf = madde_numarasi(no)
    on = {"gecici": r"(?:GEÇİCİ|Geçici)\s+", "ek": r"(?:EK|Ek)\s+"}.get(tur, "")
    harf_kalibi = rf"\s*/\s*[{harf}{harf.lower()}]" if harf else rf"(?!\s*/\s*[{_HARF}])"
    bas = re.search(rf"(?m)^\s*{on}(?:MADDE|Madde)\s*0*{sayi}{harf_kalibi}\s*[-–]", metin)
    if not bas and not harf and not tur:
        # eski PDF'lerde tire düşebiliyor: asıl madde için tiresiz biçimi de dene
        bas = re.search(rf"(?m)^\s*{on}(?:MADDE|Madde)\s*0*{sayi}\b(?!\s*/)", metin)
    if not bas:
        return None
    kalan = metin[bas.end():]
    son = re.search(rf"(?m)^\s*{_BASLIK}", kalan)
    if son and not tur and not harf:
        # asıl maddede bir sonraki numaraya kadar git (metin içi satır başı atıflarına takılmamak için)
        sonraki = re.search(rf"(?m)^\s*(?:MADDE|Madde)\s*0*(?:{sayi}\s*/\s*[{_HARF}]|{sayi + 1}\b)", kalan)
        son = sonraki or son
    bitis = bas.end() + son.start() if son else bas.start() + 2500
    return re.sub(r"[ \t]+", " ", metin[bas.start():bitis]).strip()


_MULGA = re.compile(
    rf"\s*{_BASLIK}\s*\((?:Mülga|Mulga)\s*:?\s*(\d{{1,2}}/\d{{1,2}}/\d{{4}})\s*[-–]\s*(\d+)\s*/\s*(\d+)\s*md"
)


def mulga_bilgisi(madde_metni: str | None) -> dict | None:
    """Madde metni yalnızca bir mülga kaydıysa tarihini ve kaldıran kanunu döndürür."""
    if not madde_metni:
        return None
    # yalnızca madde başlığının hemen ardından gelen kayıt: bir fıkranın mülga olması maddeyi mülga yapmaz
    m = _MULGA.match(madde_metni)
    if not m:
        return None
    return {"mulga_tarihi": m.group(1), "kaldiran_kanun": m.group(2), "kaldiran_madde": int(m.group(3))}


def gecis_uyarisi(atif: str, mulga: dict) -> str:
    return (
        f"{atif} {mulga['mulga_tarihi']} tarihinde {mulga['kaldiran_kanun']} sayılı Kanunla yürürlükten "
        f"kaldırılmıştır. Mülga olması dosyaya uygulanmadığı anlamına gelmez: kaldırma tarihinden önce "
        f"açılmış (derdest) dava, yapılmış işlem ya da doğmuş hak için geçiş hükmüne bakın. "
        f"Önce kaldıran kanunun geçici maddelerini (kanun_metni_getir(\"{mulga['kaldiran_kanun']}\") ya da "
        f"mevzuat_ara(\"{mulga['kaldiran_kanun']}\")), sonra bu kanunun geçici maddelerini "
        f"(madde_getir(kanun, \"geçici 1\") ...) okuyun. Geçiş hükmü yoksa derdest davalarda usul "
        f"kuralının derhal uygulanması ilkesini ve kazanılmış hakları ayrıca değerlendirin; "
        f"dilekçede maddeyi mülga olduğunu belirterek ve geçiş durumunu açıklayarak anın."
    )


def madde(kanun: str, madde_no: int | str) -> dict:
    """Bir kanunun belirli maddesinin resmî güncel metnini döndürür.

    madde_no: 344, "5/A", "geçici 1", "ek 2".
    Dönen: {kanun, madde_no, mevzuat_id, kaynak, metin, atif, uyari, mulga}
    `metin` None ise madde bulunamamıştır (numara yanlış ya da mülga olabilir).
    """
    etiket = madde_etiketi(madde_no)
    tm = tam_metin(kanun)
    m = _madde_ayikla(tm["metin"], madde_no)
    atif = f"{tm['kanun']} {etiket}"
    mulga = mulga_bilgisi(m)
    if not m:
        uyari = (f"{etiket} metinde bulunamadı. Numara yanlış olabilir ya da madde "
                 f"mülga/değişik olabilir. Kaynağı elle kontrol edin: {tm['kaynak']}")
    elif mulga:
        uyari = gecis_uyarisi(atif, mulga)
    else:
        uyari = None
    return {
        "kanun": tm["kanun"],
        "madde_no": madde_no,
        "mevzuat_id": tm["mevzuat_id"],
        "kaynak": tm["kaynak"],
        "metin": m,
        "atif": f"{atif} (kaynak: {tm['kaynak']})",
        "mulga": mulga,
        "uyari": uyari,
    }


def _temizle(ad: str) -> str:
    """Arama sonucundaki vurgulama <span>'larını temizler."""
    return re.sub(r"<[^>]+>", "", ad).strip()


def ara(ifade: str, nerede: str = "Baslik", adet: int = 10) -> dict:
    """mevzuat.gov.tr'de kanun arar (yalnızca Kanunlar; MevzuatTur=1).

    nerede: "Baslik" (kanun adında), "Icerik" (tam metinde) ya da "Tumu".
    Dönen her sonuç `mevzuat_id` taşır; bu kimlik madde_getir/kanun_metni_getir'e
    doğrudan verilebilir (registry'de olmayan kanunlar dahil).
    """
    nerede = nerede if nerede in _NEREDE else "Baslik"
    adet = max(1, min(adet, 50))
    # Türkçe karakterler arama uç noktasında Base64 (UTF-8) olarak gönderiliyor
    b64 = base64.b64encode(ifade.encode("utf-8")).decode()
    bos_kolon = {"data": None, "name": "", "searchable": True,
                 "orderable": False, "search": {"value": "", "regex": False}}
    govde = {
        "draw": 1,
        "columns": [bos_kolon, bos_kolon, bos_kolon],
        "order": [],
        "start": 0,
        "length": adet,
        "search": {"value": "", "regex": False},
        "parameters": {"AranacakIfade": b64, "AranacakYer": nerede,
                       "TamCumle": False, "MevzuatTur": 1, "GenelArama": True},
    }
    veri = ortak.json_al("POST", _ARAMA, json=govde, timeout=_TIMEOUT, verify=_SSL)
    sonuclar = []
    for x in veri.get("data", []) or []:
        no = str(x.get("mevzuatNo", "")).strip()
        mid = f"{x.get('mevzuatTur')}.{x.get('mevzuatTertip')}.{no}"
        sonuclar.append({
            "ad": _temizle(x.get("mevAdi", "")),
            "no": no,
            "mevzuat_id": mid,
            "tur": x.get("mevzuatTurEnumString"),
            "kabul_tarihi": x.get("kabulTarih"),
            "resmi_gazete": x.get("resmiGazeteTarihi"),
            "kaynak": f"{_BASE}/{mid}.pdf",
        })
    return {"ifade": ifade, "nerede": nerede,
            "toplam": veri.get("recordsTotal", 0), "sonuclar": sonuclar}
