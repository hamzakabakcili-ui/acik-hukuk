# Üçüncü taraf kod

`turk_hukuku_ictihat/` ve `turk_hukuku_mevzuat/` dizinleri, Aydın Can Polatkan'ın MIT lisanslı
projelerinden değiştirilmeden alınmıştır:

| Dizin | Kaynak | Commit |
|---|---|---|
| turk_hukuku_ictihat/ | https://github.com/aydincan/turk-hukuku-ictihat-mcp (v0.5.1) | e6ce1d4 (2026-10-15) |
| turk_hukuku_mevzuat/ | https://github.com/aydincan/turk-hukuku-mevzuat-mcp (v0.1.4) | 9493c03 (2026-10-15) |

Tek fark: `acik_hukuk/server.py` çalışırken User-Agent'ı `acik-hukuk/<sürüm>` olarak ayarlar.
Güncellemek için bu dizinleri yukarıdaki depoların yeni sürümüyle değiştirip tabloyu güncelleyin.

# Yöntem kaynağı (dilekçe modülü)

`acik_hukuk/dilekce/` ve `acik_hukuk/skills/dilekce-taslak/` içindeki dilekçe yapısı, üslup ve biçim
kuralları Av. Ufuk Tekin'in TBB Eğitim Merkezi çevrim içi eğitimi "Dilekçe Yazım Teknikleri"nden
(https://www.youtube.com/watch?v=rMbfd4QeUJU) ve *Bir Dilekçenin Anatomisi* kitabındaki yaklaşımdan
özetlenmiştir. Eğitimden metin aktarılmamış, kurallar kendi cümlelerimizle yazılmıştır. Kanun maddeleri
mevzuat.gov.tr'deki güncel metinlerle karşılaştırılmıştır.

UDF yazıcısı, UYAP Doküman Editörü'nün açık bir şartnamesi olmadığından gerçek UDF dosyalarının XML
yapısı incelenerek yazılmıştır; dosyaların içeriği okunmamış ve depoya alınmamıştır.
