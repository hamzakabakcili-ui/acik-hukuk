"""Ağsız MCP el sıkışması: sunucuyu verilen komutla başlatır, araç listesini doğrular.

Kullanım: python tests/mcp_el_sikisma.py <acik-hukuk yolu>
"""
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

BEKLENEN = {"ictihat_ara", "karar_getir", "madde_getir", "mevzuat_ara", "kanun_metni_getir", "bilinen_kanunlar",
            "dilekce_denetle", "dilekce_kaydet"}


async def main() -> int:
    p = StdioServerParameters(command=sys.argv[1], args=["sunucu"])
    async with stdio_client(p) as (r, w), ClientSession(r, w) as s:
        bilgi = await asyncio.wait_for(s.initialize(), 30)
        araclar = {t.name for t in (await s.list_tools()).tools}
        print("sunucu:", bilgi.serverInfo.name, bilgi.serverInfo.version, "araçlar:", sorted(araclar))
        if not (BEKLENEN <= araclar and bilgi.serverInfo.name == "acik-hukuk"):
            return 1
        # ağ gerektirmeyen bir araç çağrısı: protokol üzerinden gerçekten çalışıyor mu?
        sonuc = await s.call_tool("dilekce_denetle", {"metin": "# A MAHKEMESİ SAYIN HAKİMLİĞİNE", "tur": "dava"})
        metin = "".join(getattr(c, "text", "") for c in sonuc.content)
        print("dilekce_denetle:", "MAKAM-SAYIN" in metin)
        return 0 if not sonuc.isError and "MAKAM-SAYIN" in metin else 1


sys.exit(asyncio.run(main()))
