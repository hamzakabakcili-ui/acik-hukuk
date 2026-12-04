"""Canlı uçtan uca test: MCP sunucusunu stdio ile başlatır, her kaynağı gerçek siteden sınar.

Çalıştırma:  python tests/canli_mcp.py [acik-hukuk komutu]   (varsayılan: python -m acik_hukuk)
Ağ gerektirir; site başına saniyede bir istek kuralı nedeniyle ~1-2 dk sürer.
"""
import asyncio
import json
import sys
import time

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HATALAR: list[str] = []


def kontrol(ad, kosul, bilgi=""):
    print(("✓ " if kosul else "✗ ") + ad + (f"  — {bilgi}" if bilgi else ""))
    if not kosul:
        HATALAR.append(ad)


async def cagir(s, arac, **arg):
    r = await s.call_tool(arac, arg)
    metin = r.content[0].text if r.content else ""
    if r.isError:
        return {"_hata": metin}
    try:
        return json.loads(metin)
    except ValueError:
        return {"_ham": metin}


async def main():
    komut = sys.argv[1:] or [sys.executable, "-m", "acik_hukuk"]
    p = StdioServerParameters(command=komut[0], args=komut[1:] + ["sunucu"])
    async with stdio_client(p) as (r, w), ClientSession(r, w) as s:
        await s.initialize()
        araclar = {t.name for t in (await s.list_tools()).tools}
        kontrol("6 araç", araclar == {"ictihat_ara", "karar_getir", "madde_getir", "mevzuat_ara",
                                       "kanun_metni_getir", "bilinen_kanunlar"}, str(sorted(araclar)))

        for mahkeme, ifade in [("yargitay", '"kira tespit" hakkaniyet'), ("danistay", "imar para cezası savunma"),
                               ("bam", "kira tespit"), ("ilk_derece", "kira tespit"), ("kyb", "adli para cezası"),
                               ("uyusmazlik", "görev hizmet kusuru"), ("anayasa", "ifade özgürlüğü"),
                               ("norm", "kira")]:
            d = await cagir(s, "ictihat_ara", ifade=ifade, mahkeme=mahkeme, adet=2)
            ilk = (d.get("sonuclar") or [{}])[0]
            kontrol(f"ara/{mahkeme}", bool(ilk.get("atif")), ilk.get("atif") or d.get("_hata", "")[:150])
            if mahkeme in ("danistay", "bam", "anayasa") and ilk.get("id"):
                k = await cagir(s, "karar_getir", karar_id=ilk["id"], mahkeme=mahkeme)
                kontrol(f"getir/{mahkeme}", bool(k.get("metin")), f"{k.get('uzunluk')} krk" if k.get("metin") else str(k)[:150])

        d = await cagir(s, "ictihat_ara", ifade="kira tespit", mahkeme="yargitay", daire="3 HD",
                        tarih_baslangic="2025", siralama="yeni", adet=3)
        ss = d.get("sonuclar") or []
        kontrol("filtre daire+tarih+yeni", bool(ss) and all("3. Hukuk Dairesi" in x["mahkeme"] and x["karar_tarihi"][-4:] >= "2025" for x in ss),
                "; ".join(x["atif"] for x in ss))
        d = await cagir(s, "ictihat_ara", ifade="tahliye", mahkeme="bam", daire="İstanbul BAM 16. HD", adet=2)
        kontrol("filtre BAM dairesi", bool(d.get("sonuclar")), d.get("daire", d.get("_hata", ""))[:120])
        d = await cagir(s, "ictihat_ara", ifade="ihtiyaç nedeniyle tahliye", mahkeme="adli", adet=4)
        kontrol("adli = Yargıtay + BAM", isinstance(d.get("toplam"), dict) and len(d.get("sonuclar", [])) >= 3, str(d.get("toplam")))
        d = await cagir(s, "ictihat_ara", ifade="kira", mahkeme="yargitay", daire="3")
        kontrol("belirsiz daire hata verir", "_hata" in d, d.get("_hata", "")[:100])

        d = await cagir(s, "ictihat_ara", ifade="kira tespit hakkaniyet indirimi", mahkeme="yargitay", adet=1, siralama="yeni")
        kid = d["sonuclar"][0]["id"]
        tam = await cagir(s, "karar_getir", karar_id=kid)
        odak = await cagir(s, "karar_getir", karar_id=kid, odak="hakkaniyet")
        tl, ol = len(tam.get("metin") or ""), len(odak.get("metin") or "")
        kontrol("odak kısaltır", odak.get("eslesen_paragraf", 0) >= 1 and 0 < ol < tl,
                f"tam {tl} → odak {ol} krk, {odak.get('eslesen_paragraf')} paragraf" if tl else str(tam)[:200])

        m = await cagir(s, "madde_getir", kanun="TBK", madde_no=344)
        kontrol("madde TBK 344", "344" in (m.get("metin") or "")[:30], (m.get("metin") or str(m))[:60])
        m = await cagir(s, "madde_getir", kanun="HMK", madde_no=119)
        kontrol("madde HMK 119", bool(m.get("metin")), (m.get("metin") or str(m))[:60])
        m = await cagir(s, "mevzuat_ara", ifade="tüketicinin korunması", adet=3)
        kontrol("mevzuat_ara", bool(m.get("sonuclar")), str(m.get("sonuclar", m))[:120])
        y = await cagir(s, "mevzuat_ara", ifade="iş sağlığı ve güvenliği risk değerlendirmesi", tur="kurum_yonetmeligi", adet=1)
        yid = (y.get("sonuclar") or [{}])[0].get("mevzuat_id", "")
        m = await cagir(s, "madde_getir", kanun=yid, madde_no=4)
        kontrol("yönetmelik maddesi", "MADDE 4" in (m.get("metin") or ""), f"{yid}: {(m.get('metin') or str(m))[:60]}")
        c = await cagir(s, "mevzuat_ara", ifade="teşkilatı", tur="cbk", adet=1)
        kontrol("CB kararnamesi arama", bool(c.get("sonuclar")), str(c.get("sonuclar", c))[:100])
        k = await cagir(s, "kanun_metni_getir", kanun="6100", parca=2)
        kontrol("kanun parça", k.get("parca") == 2 and k.get("toplam_parca", 0) > 2, f"{k.get('parca')}/{k.get('toplam_parca')}")


t = time.time()
asyncio.run(main())
print(f"\n{len(HATALAR)} hata, {time.time() - t:.0f} sn" + (": " + ", ".join(HATALAR) if HATALAR else ""))
sys.exit(1 if HATALAR else 0)
