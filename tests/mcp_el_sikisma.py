"""Ağsız MCP el sıkışması: sunucuyu verilen komutla başlatır, araç listesini doğrular.

Kullanım: python tests/mcp_el_sikisma.py <acik-hukuk yolu>
"""
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

BEKLENEN = {"ictihat_ara", "karar_getir", "madde_getir", "mevzuat_ara", "kanun_metni_getir", "bilinen_kanunlar"}


async def main() -> int:
    p = StdioServerParameters(command=sys.argv[1], args=["sunucu"])
    async with stdio_client(p) as (r, w), ClientSession(r, w) as s:
        bilgi = await asyncio.wait_for(s.initialize(), 30)
        araclar = {t.name for t in (await s.list_tools()).tools}
        print("sunucu:", bilgi.serverInfo.name, bilgi.serverInfo.version, "araçlar:", sorted(araclar))
        return 0 if BEKLENEN <= araclar and bilgi.serverInfo.name == "acik-hukuk" else 1


sys.exit(asyncio.run(main()))
