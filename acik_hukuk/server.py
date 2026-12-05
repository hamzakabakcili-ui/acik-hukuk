"""Tek MCP sunucusu: içtihat (Yargıtay, BAM/ilk derece, Danıştay, AYM) + mevzuat.

Kaynaklara bağlanan kod aydincan/turk-hukuku-ictihat-mcp ve -mevzuat-mcp'den (MIT)
olduğu gibi alındı (turk_hukuku_ictihat/, turk_hukuku_mevzuat/). Bu dosya ikisini tek
sunucuda birleştirir ve uzun metinleri parça parça döndürerek token harcamasını azaltır.
"""
from __future__ import annotations

import re
from functools import partial

import anyio
from mcp.server.fastmcp import FastMCP

from turk_hukuku_ictihat import anayasa
from turk_hukuku_ictihat import ortak as ictihat_ortak
from turk_hukuku_ictihat.ortak import karar_onbellegi
from turk_hukuku_mevzuat import mevzuat, registry

from . import REPO_URL, __version__, bedesten, dilekce, mevzuat_ek

# Kaynak sitelere kendimizi dürüstçe tanıtalım (çatal olduğumuz için kendi adımızla).
ictihat_ortak.USER_AGENT = f"acik-hukuk/{__version__} (+{REPO_URL})"

PARCA_BOYU = 12_000  # karakter; ~3-4 bin token

mcp = FastMCP(
    "acik-hukuk",
    instructions=(
        "Türk hukuku araçları (Yargıtay, Danıştay, BAM, ilk derece, AYM, Uyuşmazlık + mevzuat). "
        "Karar veya kanun maddesine atıf yapmadan önce mutlaka ictihat_ara / madde_getir ile "
        "resmî kaynaktan doğrula; künyeyi (daire, E., K., T.) araç çıktısından aynen al, asla "
        "hafızadan yazma. Okumadığın kararın içeriğini anlatma. Önerilen akış (hukuki-arastirma "
        "skill'i varsa onu izle): madde_getir ile mevzuat → ictihat_ara ile geniş arama (çok "
        "sözcüklü terimi tırnakla: \"işe iade\") → sonuçlarda sık geçen daireyle daire=... ve "
        "siralama=\"yeni\" ile güncel arama → karar_getir(odak=...) ile ilgili paragrafları oku → "
        "künyeli, kaynak linkli not. Doğrulanmamış yan bilgiyi (doğrulanmadı) diye işaretle. "
        "Dilekçe yazarken dilekce-taslak skill'ini izle; taslağı dilekce_denetle ile hatasız "
        "geçir, dilekce_kaydet ile .udf (UYAP) ve/veya .docx olarak kaydet."
    ),
)


def _parcala(sonuc: dict, parca: int) -> dict:
    """sonuc['metin']'i PARCA_BOYU'luk dilimlere böler, istenen dilimi döndürür."""
    metin = sonuc.get("metin")
    if not metin:
        return sonuc
    toplam = max(1, -(-len(metin) // PARCA_BOYU))
    parca = min(max(1, int(parca)), toplam)
    bas = (parca - 1) * PARCA_BOYU
    cikti = dict(sonuc)
    cikti["metin"] = metin[bas: bas + PARCA_BOYU]
    cikti["parca"] = parca
    cikti["toplam_parca"] = toplam
    if parca < toplam:
        cikti["devam"] = f"Metnin devamı için aynı çağrıyı parca={parca + 1} ile yap."
    return cikti


# --- İçtihat -----------------------------------------------------------------

_TAKMA = {
    "yargitay": "yargitay", "yargitay karari": "yargitay",
    "danistay": "danistay", "idari": "danistay", "idare": "danistay",
    "bam": "bam", "emsal": "bam", "istinaf": "bam", "bolge adliye": "bam", "uyap": "bam",
    "ilk derece": "ilk_derece", "ilk_derece": "ilk_derece", "yerel": "ilk_derece",
    "kyb": "kyb", "kanun yararina bozma": "kyb",
    "uyusmazlik": "uyusmazlik", "uyusmazlik mahkemesi": "uyusmazlik",
    "anayasa": "anayasa", "aym": "anayasa", "bireysel basvuru": "anayasa", "bireysel": "anayasa",
    "norm": "norm", "norm denetimi": "norm", "iptal": "norm",
    "adli": "adli",
}
_GECERLI = "yargitay, danistay, bam, ilk_derece, kyb, uyusmazlik, anayasa, norm, adli"


def _mahkeme(mahkeme: str | None) -> str:
    m = bedesten.sade(mahkeme or "yargitay").strip().replace("-", " ")
    if m not in _TAKMA:
        raise ValueError(f"mahkeme şunlardan biri olmalı: {_GECERLI}")
    return _TAKMA[m]


@mcp.tool()
async def ictihat_ara(
    ifade: str,
    mahkeme: str = "yargitay",
    daire: str | None = None,
    tarih_baslangic: str | None = None,
    tarih_bitis: str | None = None,
    siralama: str = "ilgili",
    adet: int = 10,
    sayfa: int = 1,
) -> dict:
    """Türk yargı kararı arar; her sonuç için künye + hazır `atif` + `id` + resmî `kaynak` linki döner.

    Bir karara atıf yapmadan ÖNCE bunu çağır; künyeyi aynen kullan, uydurma. Tam metin ya da
    ilgili paragraflar için `id`'yi aynı `mahkeme` ile `karar_getir`'e ver.

    mahkeme: "yargitay" (varsayılan), "danistay", "bam" (Bölge Adliye, istinaf hukuk),
        "ilk_derece" (asliye/sulh vb. hukuk), "kyb" (kanun yararına bozma),
        "uyusmazlik" (Uyuşmazlık Mahkemesi), "anayasa" (AYM bireysel başvuru),
        "norm" (AYM iptal/itiraz), "adli" (Yargıtay + BAM birlikte).
    ifade: sözcüklerin HEPSİ geçmeli. Çok sözcüklü hukuki terimi MUTLAKA tırnakla yaz
        ("işe iade", "kira tespit"; tırnaksız 'işe iade' alakasız kararlar getirir), hariç tutmak
        için eksi (-ceza), alternatif için "veya". 1 tırnaklı terim + 1-2 sözcük en iyisidir;
        çok sayıda tırnaklı ifade sonucu sıfırlar. Sonuç çok azsa sözcük çıkar, çok fazlaysa
        daire/tarih ekle.
    daire: ör. "3. Hukuk Dairesi" / "3 HD", "12 CD", "HGK", "CGK"; Danıştay "6. Daire",
        "İDDK", "VDDK"; BAM "İstanbul BAM 16. HD". (anayasa/norm'da kullanılmaz)
    tarih_baslangic / tarih_bitis: karar tarihi aralığı, ör. "2023" ya da "2024-06-30".
    siralama: "ilgili" (varsayılan, servis sırası) ya da "yeni" (en yeni karar önce). Güncel
        içtihat için siralama="yeni" ve/veya tarih_baslangic kullan.
    adet: 1-50 (5-10 yeterli). sayfa: 1'den başlar.
    """
    m = _mahkeme(mahkeme)
    filtre = dict(daire=daire, tarih_baslangic=tarih_baslangic, tarih_bitis=tarih_bitis, siralama=siralama)
    if m in ("anayasa", "norm"):
        istemci = anayasa if m == "anayasa" else anayasa.norm
        sonuc = await anyio.to_thread.run_sync(partial(istemci.ara, ifade, adet=adet, sayfa=sayfa))
        if daire or tarih_baslangic or tarih_bitis or bedesten.sade(siralama) != "ilgili":
            sonuc["uyari"] = "AYM aramasında daire/tarih/sıralama filtresi desteklenmez; yok sayıldı."
    elif m == "adli":
        yarim = max(1, int(adet) // 2)
        y = await anyio.to_thread.run_sync(partial(bedesten.ara, ifade, "yargitay", adet=adet - yarim if adet > 1 else 1, sayfa=sayfa, **filtre))
        filtre_bam = {**filtre, "daire": None}  # Yargıtay dairesi BAM'da anlamsız
        b = await anyio.to_thread.run_sync(partial(bedesten.ara, ifade, "bam", adet=yarim, sayfa=sayfa, **filtre_bam))
        sonuc = {"ifade": ifade, "sayfa": sayfa,
                 "toplam": {"yargitay": y["toplam"], "bam": b["toplam"]},
                 "sonuclar": y["sonuclar"] + b["sonuclar"]}
    else:
        sonuc = await anyio.to_thread.run_sync(partial(bedesten.ara, ifade, m, adet=adet, sayfa=sayfa, **filtre))
    sonuc["mahkeme_turu"] = m
    return sonuc


AZAMI_ODAK_PARAGRAF = 8


def _odakla(sonuc: dict, odak: str) -> dict:
    """Metinden `odak` terimlerini en çok kapsayan paragrafları (ve komşularını) döndürür.

    Paragraflar eşleşen FARKLI terim sayısına göre puanlanır; en yüksek puanlı en çok
    AZAMI_ODAK_PARAGRAF paragraf seçilir. Böylece her kararın başlığında geçen genel sözcükler
    ("savunma" → "İDDİA VE SAVUNMALARININ ÖZETİ") tek başına paragraf seçtirmez.
    """
    metin = sonuc.get("metin") or ""
    terimler = []
    for ifade, sozcuk in re.findall(r'"([^"]+)"|(\S+)', odak):
        t = bedesten.sade(ifade or sozcuk).strip()
        if len(t) >= 3 and t not in terimler:
            terimler.append(t)
    paragraflar = [p for p in re.split(r"\n\s*\n|\n", metin) if p.strip()]
    if not terimler or not paragraflar:
        return sonuc
    sade_p = [bedesten.sade(p) for p in paragraflar]
    puan = [sum(t in p for t in terimler) for p in sade_p]
    en_iyi = max(puan)
    cikti = dict(sonuc)
    if en_iyi == 0:
        cikti = _parcala(sonuc, 1)
        cikti["odak_uyari"] = f"Metinde '{odak}' geçmiyor; kararın ilk parçası döndürüldü. Karar konuyla ilgisiz olabilir."
        return cikti
    # Çok terimli odakta yalnız tek terim eşleşen paragrafları, daha iyileri varsa alma
    esik = en_iyi if len(terimler) >= 2 and en_iyi >= 2 else 1
    adaylar = sorted((i for i, p in enumerate(puan) if p >= esik), key=lambda i: (-puan[i], i))
    isabet = sorted(adaylar[:AZAMI_ODAK_PARAGRAF])
    secili = sorted({j for i in isabet for j in (i - 1, i, i + 1) if 0 <= j < len(paragraflar)} | {0, 1, 2})
    parcalar, onceki = [], -1
    for j in secili:
        if onceki >= 0 and j != onceki + 1:
            parcalar.append("[…]")
        parcalar.append(paragraflar[j].strip())
        onceki = j
    if secili[-1] < len(paragraflar) - 1:
        parcalar.append("[…]")
    govde = "\n".join(parcalar)
    if len(govde) > PARCA_BOYU:
        govde = govde[:PARCA_BOYU] + "\n[… kısaltıldı; daha dar odak ya da parca ile tam metin iste]"
    cikti["metin"] = govde
    cikti["hukum_bolumu"] = "\n".join(p.strip() for p in paragraflar[-3:])[-2000:]
    cikti["odak"] = odak
    cikti["eslesen_paragraf"] = len(isabet)
    cikti["terim_kapsami"] = f"{en_iyi}/{len(terimler)}"
    if en_iyi < len(terimler):
        cikti["odak_uyari"] = (f"Hiçbir paragraf terimlerin hepsini içermiyor (en iyi {en_iyi}/{len(terimler)}); "
                               "karar konuyla kısmen ilgili olabilir.")
    cikti["not"] = "Yalnızca ilgili paragraflar; tam metin için odak vermeden karar_getir çağır."
    return cikti


@mcp.tool()
async def karar_getir(karar_id: str, mahkeme: str = "yargitay", parca: int = 1, odak: str | None = None) -> dict:
    """Kararın resmî metnini getirir (id + mahkeme, ictihat_ara sonucundan).

    TOKEN TASARRUFU: Kararın tamamı gerekmiyorsa `odak` ver (ör. odak='"hakkaniyet indirimi"' ya da
    odak="performans savunma"); bu terimleri en çok içeren paragraflar + künye + hüküm bölümü
    döner. Ayırt edici terimler seç (her kararda geçen "dava", "savunma" tek başına zayıftır).
    `odak_uyari` gelirse karar konuyla ilgisiz olabilir: atıf yapmadan önce kontrol et.
    Tam metin ~12.000 karakterlik parçalarla gelir; `toplam_parca` > 1 ise gerekirse parca=2...
    Künyeyi ve alıntıları aynen aktar. `mahkeme` aramadakiyle aynı olmalı (adli/yargitay/danistay/
    bam/ilk_derece/kyb/uyusmazlik hepsi aynı kaynaktır; anayasa ve norm ayrıdır).
    """
    m = _mahkeme(mahkeme)
    if m in ("anayasa", "norm") and str(karar_id).strip().isdigit():
        m = "yargitay"  # Bedesten id'si yanlış mahkemeyle verilmiş
    kaynak_turu = m if m in ("anayasa", "norm") else "bedesten"
    anahtar = (kaynak_turu, str(karar_id).strip())
    sonuc = karar_onbellegi.al(anahtar)
    if sonuc is None:
        if kaynak_turu == "anayasa":
            sonuc = await anyio.to_thread.run_sync(partial(anayasa.karar, karar_id))
        elif kaynak_turu == "norm":
            sonuc = await anyio.to_thread.run_sync(partial(anayasa.norm.karar, karar_id))
        else:
            sonuc = await anyio.to_thread.run_sync(partial(bedesten.karar, karar_id))
        karar_onbellegi.koy(anahtar, sonuc)
    sonuc = _odakla(sonuc, odak) if odak and odak.strip() else _parcala(sonuc, parca)
    sonuc["mahkeme_turu"] = m
    return sonuc


# --- Mevzuat -----------------------------------------------------------------

def _kanun_disi(kimlik: str) -> bool:
    k = mevzuat_ek.kimlik_mi(kimlik)
    return bool(k and k[0] != 1)


@mcp.tool()
async def madde_getir(kanun: str, madde_no: int | str) -> dict:
    """Bir mevzuat maddesinin RESMÎ güncel metnini getirir (mevzuat.gov.tr).

    Maddeye atıf yapmadan önce bunu çağır. `metin` None ise madde yok: uydurma, `uyari`yı
    aktar. `mulga` doluysa madde yürürlükten kalkmıştır: `uyari`daki geçiş hükmü adımlarını
    izle (derdest dosyada mülga madde hâlâ uygulanabilir).
    madde_no: 344, "5/A", "geçici 1", "ek 2".
    kanun: kısaltma ("TBK", "HMK", "İİK", "İK"), kanun numarası ("6098") ya da mevzuat_id
        ("1.5.6098"). Yönetmelik, tebliğ, CB kararnamesi vb. için mevzuat_ara'dan gelen
        mevzuat_id'yi ver (ör. "7.5.47398", "19.5.1").
    """
    if _kanun_disi(kanun):
        return await anyio.to_thread.run_sync(partial(mevzuat_ek.madde, kanun, madde_no))
    return await anyio.to_thread.run_sync(partial(mevzuat.madde, kanun, madde_no))


@mcp.tool()
async def mevzuat_ara(ifade: str, tur: str = "kanun", nerede: str = "Baslik", adet: int = 10) -> dict:
    """mevzuat.gov.tr'de mevzuat arar; dönen `mevzuat_id` madde_getir / kanun_metni_getir'e verilir.

    tur: "kanun" (varsayılan), "hepsi", "yonetmelik" (CB/BKK), "kurum_yonetmeligi"
        (bakanlık/kurum yönetmelikleri: çoğu yönetmelik buradadır), "teblig", "cbk"
        (Cumhurbaşkanlığı kararnamesi), "cb_yonetmeligi", "cb_karari", "cb_genelgesi", "khk",
        "tuzuk", "universite_yonetmeligi". Türünden emin değilsen "hepsi".
    nerede: "Baslik" (adında), "Icerik" (tam metinde) ya da "Tumu". adet: 1-50.
    """
    return await anyio.to_thread.run_sync(partial(mevzuat_ek.ara, ifade, tur=tur, nerede=nerede, adet=adet))


@mcp.tool()
async def kanun_metni_getir(kanun: str, parca: int = 1) -> dict:
    """Kanunun ya da başka bir mevzuatın (mevzuat_id ile) RESMÎ güncel tam metnini parça parça getirir.

    Tek madde için madde_getir kullan. kanun: "TMK", "4721", "1.5.4721" ya da "7.5.47398".
    """
    if _kanun_disi(kanun):
        sonuc = await anyio.to_thread.run_sync(partial(mevzuat_ek.tam_metin, kanun))
    else:
        sonuc = await anyio.to_thread.run_sync(partial(mevzuat.tam_metin, kanun))
    return _parcala(sonuc, parca)


@mcp.tool()
def bilinen_kanunlar() -> list[dict]:
    """Yaygın kanunların kısaltma/numara/kimlik dizini (kayıtta olmayanlar da numarayla çağrılabilir)."""
    return registry.liste()


# --- Dilekçe -----------------------------------------------------------------

@mcp.tool()
def dilekce_denetle(metin: str, tur: str = "dava") -> dict:
    """Dilekçe taslağını usul ve yazım kurallarına göre denetler (metni değiştirmez).

    Kullanım: dilekce-taslak skill'indeki işaretlemeyle yazılmış metni ver; `hata`ları düzelt,
    `uyari`ları değerlendir, tekrar çağır (en çok 3 tur). Bıraktığın uyarıları avukata bildir.
    Denetlenenler: HMK 119/129/342/364 ve İYUK 3'e göre bölümler; makam başlığı ("Sayın",
    "Nöbetçi", "Hakimliği", kesme); taraf sıfatı; konu; vakıa numarası; madde düzeyinde
    dayanak; sonuç bölümü ("arz", gerekçe, masraf kalıbı); kişiselleştirme ("bizden");
    meslektaşa saldırı; künyesiz "yerleşik içtihat"; gereksiz kelime; aşırı vurgu; "Av." unvanı.
    tur: dava, cevap, cevaba_cevap, ikinci_cevap, istinaf, temyiz, istinafa_cevap, beyan,
        itiraz, bilirkisi_itiraz, islah, idari_dava, ceza, sikayet, tutukluluga_itiraz,
        ihtarname, diger.
    """
    return dilekce.denetle(metin, tur)


@mcp.tool()
def dilekce_kaydet(metin: str, dosya_yolu: str = "", bicim: str = "ikisi") -> dict:
    """Dilekçeyi UYAP (.udf) ve/veya Word (.docx) dosyası olarak kaydeder.

    Biçim: Times New Roman 12, başlık 14 kalın ortalı, 1,5 satır aralığı, kenarlar 2,5 cm,
    sol 3,5 cm, iki yana yaslı; etiketli satırlar iki noktaya hizalı. Önce dilekce_denetle'den
    hatasız geçir. bicim: "udf", "docx" ya da "ikisi" (varsayılan). dosya_yolu: tam yol
    önerilir (uzantısız da olur); boş ya da göreli ise ~/Documents/Dilekceler altına yazılır.
    Dosya adına kişisel veri koyma. Aynı adlı dosya varsa üzerine yazılmaz, "-2" eki verilir;
    dönen `dosyalar` yolunu kullanıcıya bildir. UDF'yi kullanıcı UYAP editöründe açıp e-imzayla imzalar.
    """
    return dilekce.kaydet(metin, dosya_yolu or None, bicim)


def calistir() -> None:
    mcp.run()
