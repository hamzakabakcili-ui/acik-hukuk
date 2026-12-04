"""Tek MCP sunucusu: içtihat (Yargıtay, BAM/ilk derece, Danıştay, AYM) + mevzuat.

Kaynaklara bağlanan kod aydincan/turk-hukuku-ictihat-mcp ve -mevzuat-mcp'den (MIT)
olduğu gibi alındı (turk_hukuku_ictihat/, turk_hukuku_mevzuat/). Bu dosya ikisini tek
sunucuda birleştirir ve uzun metinleri parça parça döndürerek token harcamasını azaltır.
"""
from __future__ import annotations

from functools import partial

import anyio
from mcp.server.fastmcp import FastMCP

from turk_hukuku_ictihat import ortak as ictihat_ortak
from turk_hukuku_ictihat import yargitay
from turk_hukuku_ictihat.ortak import karar_onbellegi
from turk_hukuku_ictihat.server import _coz
from turk_hukuku_mevzuat import mevzuat, registry

from . import REPO_URL, __version__

# Kaynak sitelere kendimizi dürüstçe tanıtalım (çatal olduğumuz için kendi adımızla).
ictihat_ortak.USER_AGENT = f"acik-hukuk/{__version__} (+{REPO_URL})"

PARCA_BOYU = 12_000  # karakter; ~3-4 bin token

mcp = FastMCP(
    "acik-hukuk",
    instructions=(
        "Türk hukuku araçları. Karar veya kanun maddesine atıf yapmadan önce mutlaka "
        "ictihat_ara / madde_getir ile resmî kaynaktan doğrula; künyeyi (daire, E., K., T.) "
        "araç çıktısından aynen al, asla hafızadan yazma. Tam metni okumadığın kararı "
        "dilekçede kullanma. Uzun metinler parça parça gelir: gerekirse parca=2,3... iste."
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

@mcp.tool()
async def ictihat_ara(ifade: str, mahkeme: str = "adli", adet: int = 10, sayfa: int = 1) -> dict:
    """Türk yargı kararı arar; her sonuç için künye + hazır `atif` + `id` + `kaynak` linki döndürür.

    Bir karara atıf yapmadan ÖNCE bunu çağır; künyeyi aynen kullan, uydurma.
    Tam metin için sonucun `id`'sini aynı `mahkeme` değeriyle `karar_getir`'e ver.

    mahkeme: "adli" (varsayılan: Yargıtay + BAM/ilk derece), "yargitay", "emsal"
             (BAM/ilk derece, UYAP Emsal), "idari" (Danıştay), "anayasa" (AYM bireysel
             başvuru), "norm" (AYM norm denetimi).
    ifade: sözcüklerin hepsi geçmeli; tam ifade için çift tırnak ("kira tespit"),
           hariç tutmak için eksi (-ceza), alternatif için "veya".
    adet: 1-50 (az tut: 5-10 yeterli). sayfa: 1'den başlar.
    """
    m, istemci = _coz(mahkeme)
    sonuc = await anyio.to_thread.run_sync(partial(istemci.ara, ifade, adet=adet, sayfa=sayfa))
    sonuc["mahkeme_turu"] = m
    return sonuc


@mcp.tool()
async def karar_getir(karar_id: str, mahkeme: str = "adli", parca: int = 1) -> dict:
    """Kararın resmî TAM metnini getirir (id + mahkeme, ictihat_ara sonucundan).

    Uzun kararlar ~12.000 karakterlik parçalar hâlinde gelir; `toplam_parca` > 1 ise ve
    gerekiyorsa parca=2, 3... ile devamını iste. Künyeyi ve alıntıları aynen aktar.
    `mahkeme`, aramada kullanılan değerle aynı olmalı.
    """
    if str(karar_id).strip().lower().startswith("yargitay:"):
        m, istemci = "yargitay", yargitay
    else:
        m, istemci = _coz(mahkeme)
    anahtar = (m, str(karar_id).strip())
    sonuc = karar_onbellegi.al(anahtar)
    if sonuc is None:
        sonuc = await anyio.to_thread.run_sync(partial(istemci.karar, karar_id))
        karar_onbellegi.koy(anahtar, sonuc)
    sonuc = _parcala(sonuc, parca)
    sonuc["mahkeme_turu"] = m
    return sonuc


# --- Mevzuat -----------------------------------------------------------------

@mcp.tool()
async def madde_getir(kanun: str, madde_no: int) -> dict:
    """Bir kanun maddesinin RESMÎ güncel metnini getirir (mevzuat.gov.tr).

    Maddeye atıf yapmadan önce bunu çağır. `metin` None ise madde yok/mülga: uydurma,
    `uyari`yı aktar. kanun: kısaltma ("TBK"), numara ("6098") ya da kimlik ("1.5.6098").
    """
    return await anyio.to_thread.run_sync(partial(mevzuat.madde, kanun, madde_no))


@mcp.tool()
async def mevzuat_ara(ifade: str, nerede: str = "Baslik", adet: int = 10) -> dict:
    """mevzuat.gov.tr'de KANUN arar; `mevzuat_id`'leri madde_getir'e verilebilir.

    nerede: "Baslik" (kanun adında), "Icerik" (tam metinde) ya da "Tumu". adet: 1-50.
    """
    return await anyio.to_thread.run_sync(partial(mevzuat.ara, ifade, nerede=nerede, adet=adet))


@mcp.tool()
async def kanun_metni_getir(kanun: str, parca: int = 1) -> dict:
    """Kanunun RESMÎ güncel tam metnini parça parça getirir. Tek madde için madde_getir kullan."""
    sonuc = await anyio.to_thread.run_sync(partial(mevzuat.tam_metin, kanun))
    return _parcala(sonuc, parca)


@mcp.tool()
def bilinen_kanunlar() -> list[dict]:
    """Yaygın kanunların kısaltma/numara/kimlik dizini (kayıtta olmayanlar da numarayla çağrılabilir)."""
    return registry.liste()


def calistir() -> None:
    mcp.run()
