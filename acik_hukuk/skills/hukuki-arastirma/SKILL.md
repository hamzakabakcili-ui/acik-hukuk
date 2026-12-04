---
name: hukuki-arastirma
description: Türk hukukunda içtihat ve mevzuat araştırması yapar, kararları ve kanun maddelerini acik-hukuk MCP araçlarıyla resmî kaynaktan doğrulayarak künyeli bir araştırma notu hazırlar. Kullanıcı Yargıtay/Danıştay/AYM/BAM kararı, emsal, içtihat, kanun maddesi veya "şu konuda hukuki durum ne" sorduğunda kullan.
---

# Hukuki araştırma (Türk hukuku)

## Temel kural: künye hafızadan yazılmaz
- Her karar atfı `ictihat_ara` ya da `karar_getir` çıktısından **aynen** alınır (daire, E., K., T.).
- Her kanun maddesi `madde_getir` ile çekilir; madde metni araç çıktısından alıntılanır.
- Araç sonuç vermediyse "bulunamadı" de. Karar numarası, tarih veya madde metni **asla tahmin edilmez**.
- Tam metnini `karar_getir` ile okumadığın kararın içeriği hakkında yorum yapma; yalnızca künyesini "okunmadı" notuyla listeleyebilirsin.

## Gizlilik
Sohbet içeriği yapay zekâ sağlayıcısının sunucularına gider (Av.K. m.36 sır saklama, KVKK).
Kullanıcı müvekkil adı, TC kimlik no, adres, telefon, dosya numarası gibi bilgi verirse bir kez
uyar ve araştırmayı **maskeli** sürdür (ör. "Müvekkil A", "davalı şirket"). Arama sorgularına
kişisel veri koyma.

## Akış
1. **Soruyu netleştir** (gerekirse tek soru sor): hukuk dalı, uyuşmazlık türü, aranan nokta (ör. "kira tespitinde hakkaniyet indirimi oranı").
2. **Mevzuat**: ilgili maddeleri `madde_getir` ile çek. Kanun numarasını bilmiyorsan `mevzuat_ara` ya da `bilinen_kanunlar`.
3. **İçtihat arama**: 2-4 farklı sorgu dene (eş anlamlılar, tam ifade için tırnak, gereksizi -ile ele). `adet` 5-10 tut. Mahkeme seçimi:
   - Özel hukuk / ceza: `adli` (Yargıtay + BAM); yalnız Yargıtay için `yargitay`
   - İdari uyuşmazlık: `idari` (Danıştay)
   - Temel hak ihlali: `anayasa`; kanunun iptali/itiraz: `norm`
4. **Seç ve oku**: en ilgili 3-5 kararın tam metnini `karar_getir` ile oku. Metin parça parça gelir; ilk parça genelde yeter, gerekçe/hüküm sonraki parçadaysa `parca=2...` iste. Gereksiz parça isteme (token).
5. **Raporla** (aşağıdaki şablon).

## Rapor şablonu
```
## Kısa cevap
(2-4 cümle)

## İlgili mevzuat
- TBK m.344: "…kısa alıntı…" (kaynak: <link>)

## İçtihat
1. <atif>  — <kaynak linki>
   Özet: … (yalnızca okunan metne dayanarak)
   Alıntı: "…kararın kendi cümlesi…"
   İlgisi: …

## Değerlendirme ve belirsizlikler
- Kararlar arasındaki farklılıklar, daire içtihadı değişiklikleri, eksik kalan noktalar.

## Kontrol listesi (avukat için)
- [ ] Künyeleri resmî sitede teyit et (kaynak linkleri)
- [ ] Kararların kesinleşme / bozma durumunu kontrol et
- [ ] Mevzuatın olay tarihindeki hâlini kontrol et (araç güncel metni getirir)
```

## Sınırlar
- Danıştay (`idari`) ve UYAP Emsal (`emsal`) aramaları şu an sitelerin bot koruması nedeniyle hata verebilir. Hata gelirse tekrar deneme; kullanıcıya hatadaki resmî site adresini ver ve "bu kaynaktan karar doğrulanamadı" de. `adli` aramasında Yargıtay sonuçları yine gelir.
- Araç **güncel** mevzuat metnini getirir; olay tarihindeki eski metin gerekebilir — bunu belirt.
- Hukuki görüş değildir; son değerlendirme avukata aittir.
