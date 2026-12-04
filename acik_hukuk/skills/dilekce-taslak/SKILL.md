---
name: dilekce-taslak
description: Türk usul hukukuna uygun dilekçe taslağı (dava, cevap, istinaf, temyiz, itiraz, ihtarname vb.) hazırlar; yalnızca acik-hukuk araçlarıyla doğrulanmış içtihat ve mevzuatı kullanır. Kullanıcı dilekçe, dava dilekçesi, cevap dilekçesi, istinaf/temyiz dilekçesi, itiraz veya ihtarname yazılmasını istediğinde kullan.
---

# Dilekçe taslağı

## Kesin kurallar
1. **Doğrulanmamış atıf yok.** Dilekçeye girecek her karar `ictihat_ara` + `karar_getir` ile bulunmuş ve tam metni okunmuş olmalı; her madde `madde_getir` ile çekilmiş olmalı. Gerekirse önce `hukuki-arastirma` skill'ini uygula.
2. Künye araç çıktısındaki `atif` dizesiyle **aynen** yazılır.
3. Olay bilgisi eksikse **uydurma**; `[…]` yer tutucu bırak ve sonda "Eksik bilgiler" listesi ver.
4. **Gizlilik:** kişisel verileri maskeli tut (`[DAVACI]`, `[TCKN]`, `[ADRES]`). Kullanıcı gerçek bilgileri dilekçeye kendisi, yerelde ekler.
5. Taslak avukat kontrolü içindir; sonuna "Taslaktır, avukat tarafından kontrol edilmelidir" notu koyma — bunu sohbette söyle, dilekçe metnine yazma.

## Önce sor (eksikse, tek mesajda)
- Dilekçe türü ve mahkeme (ör. "İstanbul Anadolu … Asliye Hukuk Mahkemesi")
- Taraflar (rolleriyle, maskeli), dosya no (varsa, maskeli)
- Olaylar kısaca, talep (ve dava değeri/harç bilgisi), süre kritik mi (istinaf 2 hafta vb.)

## Yapı (HMK m.119'daki unsurları karşıla)
```
<MAHKEME ADI>'NA                         (ortalı, büyük harf)

DOSYA NO        : (varsa)
DAVACI          : [DAVACI] — [TCKN] — [ADRES]
VEKİLİ          : Av. [AD SOYAD] — [ADRES]
DAVALI          : [DAVALI] — [ADRES]
KONU            : (tek cümle, talep sonucunu özetler)
DAVA DEĞERİ     : (gerekiyorsa)

AÇIKLAMALAR     :
1. … (numaralı, kronolojik, her paragraf tek olgu)
2. …

HUKUKİ NEDENLER : TBK m.…, HMK m.…, ilgili mevzuat
HUKUKİ DELİLLER : Tanık, bilirkişi, keşif, … sayılı dosya, her türlü yasal delil
SONUÇ VE İSTEM  : Yukarıda açıklanan nedenlerle; 1) … 2) Yargılama giderleri ve
                  vekâlet ücretinin karşı tarafa yükletilmesine karar verilmesini
                  saygılarımızla vekâleten arz ve talep ederiz. [TARİH]

                                                        Davacı Vekili
                                                        Av. [AD SOYAD]
EKLER: 1- Vekâletname 2- …
```
- İçtihatlar AÇIKLAMALAR içinde, ilgili olgunun hemen ardından: *"Nitekim Yargıtay 3. HD, E.…, K.…, T.… sayılı kararında; "…kısa alıntı…" şeklinde hüküm kurulmuştur."*
- Cevap/istinaf/temyiz dilekçelerinde yapıyı türüne uyarla (ör. istinafta "İSTİNAF NEDENLERİ", "İLK DERECE KARARININ KALDIRILMASI İSTEMİ").
- Dil: resmî, kısa cümleli, "arz ederiz" üslubu; abartılı sıfatlardan kaçın.

## Teslim
1. Dilekçe metni (Markdown, kopyalanabilir).
2. **Kullanılan kaynaklar** tablosu: atıf · kaynak linki · dilekçedeki yeri.
3. **Eksik bilgiler** ve **avukatın kontrol etmesi gerekenler** (süre, harç, görevli/yetkili mahkeme, arabuluculuk dava şartı vb.).
4. Kullanıcı isterse dosya olarak kaydet (`.docx` ya da `.md`); UYAP'a yüklemek için Word'den UDF'ye çevrilebilir.
