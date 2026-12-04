---
name: hukuki-arastirma
description: Türk hukukunda içtihat ve mevzuat araştırması yapar; Yargıtay, Danıştay, BAM, ilk derece, AYM ve Uyuşmazlık Mahkemesi kararlarını ve kanun maddelerini acik-hukuk MCP araçlarıyla resmî kaynaktan doğrulayarak künyeli bir araştırma notu hazırlar. Kullanıcı karar, emsal, içtihat, Yargıtay/Danıştay görüşü, kanun maddesi ya da "şu konuda hukuki durum ne" sorduğunda kullan.
---

# Hukuki araştırma (Türk hukuku)

## Temel kural: künye hafızadan yazılmaz
- Her karar atfı `ictihat_ara` / `karar_getir` çıktısındaki `atif` dizesinden **aynen** alınır.
- Her kanun maddesi `madde_getir` ile çekilir; metin araç çıktısından alıntılanır.
- Araç sonuç vermediyse "bulunamadı" de. Karar numarası, tarih, daire ya da madde metni **asla tahmin edilmez**.
- Metnini (`karar_getir`, tam ya da `odak` ile) okumadığın kararın içeriğini anlatma; yalnızca künyesini "okunmadı" notuyla verebilirsin.
- Hafızandaki "bilinen içtihat"ı yalnızca **arama fikri** olarak kullan; araçla bulamazsan rapora koyma.
- Araçla doğrulamadığın yan bilgileri (bir maddenin hangi kanunla, hangi tarihte değiştiği; içtihadı birleştirme kararı numarası; yönetmelik hükmü vb.) ya araçla doğrula ya da cümlenin sonuna **"(doğrulanmadı)"** yaz.

## Gizlilik
Sohbet içeriği yapay zekâ sağlayıcısına gider (Av.K. m.36 sır saklama, KVKK). Kullanıcı müvekkil adı,
TC kimlik no, adres, telefon, dosya numarası verirse bir kez uyar ve **maskeli** sürdür ("Müvekkil A",
"davalı şirket"). Arama sorgularına kişisel veri koyma.

## Mahkeme seçimi (`ictihat_ara` → `mahkeme`)
| Uyuşmazlık | mahkeme |
|---|---|
| Özel hukuk, ticaret, iş, icra, ceza (temyiz) | `yargitay` |
| Aynı konu, istinaf aşaması / bölgesel uygulama | `bam` (ya da ikisi birden: `adli`) |
| İlk derece mahkemelerinin uygulaması (nadiren gerekir) | `ilk_derece` |
| İdari işlem, vergi, imar, kamu görevlisi, tam yargı | `danistay` |
| Temel hak ihlali (bireysel başvuru) | `anayasa` |
| Kanun hükmünün iptali / itiraz yolu | `norm` |
| Adli-idari yargı görev uyuşmazlığı | `uyusmazlik` |
| Kanun yararına bozma | `kyb` |

## Arama tekniği
- `ifade` = **2-4 anahtar kavram**, cümle değil. Sözcüklerin hepsi aranır (VE).
  - Teknik terimi tırnakla sabitle: `"hakkaniyet indirimi" kira`
  - Gürültüyü ele: `tahliye "ihtiyaç nedeniyle" -işyeri`
  - Eş anlamlı için `veya`: `"manevi tazminat" "kişilik hakkı" veya "kişilik hakları"`
- Sonuç **0** → sözcük çıkar, tırnağı kaldır, eş anlamlı dene. Sonuç **binlerce** → tırnak, daire ya da tarih ekle.
- **Daireyi verilerden bul:** Önce filtresiz ara; sonuçlarda en sık geçen daire konunun görevli dairesidir. Sonra `daire=` (ör. "3 HD", "12 CD", "HGK", Danıştay "6. Daire", "İDDK") ile daralt. Yargıtay iş bölümü yıllara göre değişir; daireyi hafızadan varsayma.
- **Güncel içtihat:** görevli daireyle bir de `siralama="yeni"` (gerekirse `tarih_baslangic="2023"`) ile ara. Eski kararlar daha sonra değişmiş olabilir; rapora en az bir güncel karar koy.
- **Üst kurullar:** önemli konularda `daire="HGK"` (Hukuk Genel Kurulu) / `"CGK"` / Danıştay `"İDDK"`, `"VDDK"` ile de ara; kurul kararları daha güçlü emsaldir.
- `adet` 5-10 tut; sayfa 2'ye ancak ilk sayfa yetersizse geç.

## Metin okuma (token tasarrufu)
- İlk tarama: `karar_getir(id, mahkeme, odak="<anahtar kavram>")` → yalnızca ilgili paragraflar + künye + hüküm bölümü gelir. Çoğu karar için bu yeterlidir.
- Dilekçede alıntı yapılacak ya da gerekçesi tartışmalı kararlar için tam metni oku (`odak` olmadan; `toplam_parca` > 1 ise gerekirse `parca=2...`).
- Hız sınırı: kaynak 20 saniyede ~5 istek kabul eder; araç bekler. Bir araştırmada **yaklaşık 6-10 arama + 3-6 karar okuma** hedefle; aynı sorguyu tekrarlama.

## Akış
1. **Soruyu netleştir** (eksikse tek soru): hukuk dalı, uyuşmazlık, aranan hukuki nokta, olay tarihi.
2. **Mevzuat:** ilgili maddeleri `madde_getir` ile çek (numara bilinmiyorsa `mevzuat_ara` / `bilinen_kanunlar`).
   Yönetmelik, tebliğ, Cumhurbaşkanlığı kararnamesi gerekiyorsa `mevzuat_ara(ifade, tur="kurum_yonetmeligi" | "teblig" | "cbk" | "hepsi")` → dönen `mevzuat_id` ile `madde_getir`.
3. **Geniş arama** → görevli daireyi bul → **daraltılmış + güncel arama** → gerekirse üst kurul araması.
4. **Oku:** en ilgili 3-5 kararı `odak` ile, kilit 1-2 kararı tam metin oku.
5. **Raporla** (şablon aşağıda). Kararlar çelişiyorsa bunu açıkça yaz; hangi görüşün güncel olduğunu tarihle göster.

## Rapor şablonu
```
## Kısa cevap
(2-4 cümle; belirsizlik varsa söyle)

## İlgili mevzuat
- TBK m.344: "…kısa alıntı…" (kaynak: <link>)

## İçtihat
1. <atif> — <kaynak linki>   [okundu: tam metin | ilgili paragraflar]
   Özet: … (yalnızca okunan metne dayanarak)
   Alıntı: "…kararın kendi cümlesi…"
   İlgisi: …

## Değerlendirme
- Yerleşik görüş / güncel eğilim / çelişen kararlar (tarihleriyle)
- Somut olaya uygulanırken dikkat edilecekler

## Kontrol listesi (avukat için)
- [ ] Künyeleri kaynak linklerinden teyit et
- [ ] Kararların kesinleşme / bozma durumunu kontrol et
- [ ] Mevzuatın olay tarihindeki hâlini kontrol et (araç güncel metni getirir)
- [ ] Taranan: <yapılan aramalar kısaca> — taranmayan: <ör. BAM, AYM>
```

## Hatalar
- "erişim sınırı" hatası: bir süre bekleyip **bir kez** tekrar dene; yine olmazsa o kaynağı atla ve raporda belirt.
- `daire` ile sonuç yoksa (`ipucu` alanı) daire adını düzelt ya da filtresiz ara.
- Hiçbir kaynakta karar bulunamazsa uydurma; "araçla doğrulanmış karar bulunamadı" yaz ve kullanıcının resmî sitelerde (karararama.yargitay.gov.tr, karararama.danistay.gov.tr, kararlarbilgibankasi.anayasa.gov.tr) arayabileceği terimleri öner.

## Sınırlar
- Araç **güncel** mevzuatı getirir; olay tarihindeki eski metin gerekebilir — bunu belirt.
- Hukuki görüş değildir; son değerlendirme avukata aittir.
