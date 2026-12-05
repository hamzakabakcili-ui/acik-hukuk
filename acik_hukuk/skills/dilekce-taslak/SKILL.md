---
name: dilekce-taslak
description: Türk usul hukukuna ve Av. Ufuk Tekin'in "dilekçenin anatomisi" yöntemine uygun dilekçe (dava, cevap, cevaba cevap, istinaf, temyiz, beyan/itiraz, idari dava, ceza, ihtarname) yazar; dilekce_denetle ile denetler, dilekce_kaydet ile UYAP (.udf) ve/veya Word (.docx) olarak kaydeder. Yalnızca acik-hukuk araçlarıyla doğrulanmış içtihat ve mevzuatı kullanır. Kullanıcı dilekçe, dava/cevap/istinaf/temyiz dilekçesi, itiraz, beyan, şikâyet ya da ihtarname yazılmasını, düzeltilmesini veya denetlenmesini istediğinde kullan.
---

# Dilekçe yazımı

İyi dilekçe, müvekkilin talebini muhatabına **eksiksiz ve en az yorarak** aktaran, hâkimin en büyük dikkatle
okuduğu metindir. Sonucu kazanan dilekçe değildir. "Uzun dilekçe yoktur, **uzatılmış** dilekçe vardır."

## Serbestlik
Bu skill bir kalıp değil, deneyimli bir meslektaşın el kitabıdır. Kesin kurallar dışındaki her şey **öneridir**:
- Şablonlar (`references/turler/`) birer **örnektir**. Bölüm sırası, ara başlıklar, numaralandırma ve anlatım
  tekniği olaya göre değiştirilir; olaya uymayan bölüm çıkarılır, gereken bölüm eklenir. Şablon doldurulmaz,
  dilekçe yazılır.
- Tekin'in üslup tercihleri ("arz" yerine "talep", başlıkta "Sayın" yok, "talep ederiz" yerine "vekil olarak
  talep ederim") varsayılandır. Kullanıcı ya da büronun yerleşik üslubu farklıysa ona uyulur.
- Kullanıcı kısa ya da hızlı bir dilekçe isterse planlama tablosu ve uzun teslim paketi atlanır.
- Hukuki argümanı kurmak, vakıaları seçmek ve sıralamak senin muhakemendir; rehberler buna yardım eder,
  yerine geçmez.

## Kesin kurallar
1. **Doğrulanmamış atıf yok.** Her karar `ictihat_ara` + `karar_getir` ile bulunmuş ve okunmuş, her madde
   `madde_getir` ile çekilmiş olmalı. Künye araç çıktısındaki `atif` dizesiyle **aynen** yazılır. Alıntı karar
   metninden kelimesi kelimesine alınır, kısaltma "(…)" ile gösterilir. Araştırma yoksa önce `hukuki-arastirma`
   akışını uygula. Kaynağı gösterilmeyen "yerleşik içtihat" iddiası yazılmaz.
2. **Uydurma yok.** Bilgi kullanıcının mesajında ya da verdiği belgelerde yoksa `[…]` yer tutucu bırak ve
   teslimde "Eksik bilgiler" listesi ver. Belgelerde olan bilgi (ad, unvan, adres, dosya no, tarih, tutar) için
   yer tutucu bırakılmaz; belgeden alınıp yazılır.
3. **Kişisel veriler.** Avukat belgeleri ya da bilgileri kendisi verdiyse dilekçe bu gerçek bilgilerle doldurulur;
   ayrıca maskelenmez. Avukat bilgileri maskeli verdiyse maske (`[DAVACI AD SOYAD]`, `[TCKN]`) olduğu gibi korunur.
   Belgede bulunmayan kimlik numarası, IBAN ya da adres tahmin edilmez.
4. Dilekçe metnine "taslaktır" notu yazılmaz. Avukat kontrolü gerektiği sohbette söylenir.
5. **Süre** varsa (cevap, istinaf, temyiz, itiraz, idari dava) ilgili madde `madde_getir` ile doğrulanır ve
   teslimde kullanıcıya hatırlatılır.
6. Teslimden önce `dilekce_denetle` **hata: 0** vermelidir. Hata düzeyinde yalnız şunlar vardır: zorunlu bölüm
   eksikliği (HMK m.119 vb.), künyesiz "yerleşik içtihat" iddiası ve karşı vekile kişisel saldırı. Geri kalan
   bulgular uyarıdır.

## Dil ve üslup
Dilekçe deneyimli bir avukatın elinden çıkmış gibi okunmalı; yapay zekâ metni gibi değil. Ayrıntı: `references/dil.md`.
- **Hukuk dili:** terim doğru ve tutarlı (kanunun terimi), cümle kısa ve tek iddialı, kanun diline yakın.
- **Somutluk:** soyut sıfat yerine tarih, tutar, belge, madde. Kesinlik delilden gelir, "açıkça" kelimesinden değil.
- **Yazma:** "önemle belirtmek gerekir ki", "unutulmamalıdır ki", "kritik öneme sahiptir", "kuşkusuz",
  "sadece … değil, aynı zamanda", paragraf sonu "Sonuç olarak/Özetle", retorik soru, art arda "bu bağlamda /
  öte yandan", uzun tire (—), üçlü sıfat dizileri, genel geçer açılış cümlesi, "Yüce Mahkemeniz" övgüsü.
- **Ton:** ölçülü, duygusuz, saygılı. Haklılık olayın kendisinden anlaşılmalı.
- Son okumada her cümleye sor: "Bunu yirmi yıllık bir avukat böyle yazar mıydı?"

## Akış

### 1. Bilgi topla (eksikse tek mesajda sor)
Dilekçe türü ve makam · taraflar ve sıfatları · dosya no ve karar bilgisi (kanun yolunda) ·
olaylar ve tarihleri · eldeki deliller · talep (ve dava değeri) · tebliğ/öğrenme tarihi (süre için).
Dilekçe ilk görüşmeyle başlar. Talebe hizmet etmeyen bilgiyi isteme, gereken bilgiyi eksik bırakma.
Belgede yazanı kullanıcıya sorma.

**Belge verildiyse önce çapraz oku.** Her belgeden aşağıdakileri çıkar ve belgeleri birbirine karşı oku. Kısa
bir not olarak tut (kullanıcıya göstermek zorunlu değil); çelişki ve dikkat çeken ayrıntı dilekçede vakıa olur:
- **Kişiler ve temsil:** kim hangi sıfatla, kimin adına imza attı, oy kullandı, tebliğ aldı (vekâletname,
  temsilci, yetkili). Aynı kişinin iki sıfatı (ör. hem yönetici hem başka ortağın vekili) ayrıca işaretlenir.
- **Tarihler:** her belgenin tarihi, tebliğ ve öğrenme tarihleri; süre ve zamanaşımı hesabı bunlardan yapılır.
- **Rakamlar:** tutar, oran, pay, nisap, faiz; belgeler arası farklar hesapla gösterilir.
- **Önceki dilekçeler:** karşı tarafın ve müvekkilin daha önce ileri sürdüğü her itiraz, def'i ve talep
  (bkz. "Önceki savunmalara sadakat").

### 2. Planla: dilekçeden önce tablo
Her vakıa için tek satır. Delili veya normu olmayan satır ya düşer ya da kullanıcıya sorulur:

| # | Vakıa (kısa) | Delil | Norm (madde) | Yargı → Talep |
|---|---|---|---|---|

Bu tabloyu kullanıcıya göster (kısa dilekçede ya da kullanıcı hızlı yazmanı isterse atla). Ardından yapısal tekniği seç: varsayılan **ters piramit** (en vurucu vakıa
başta); süreç anlatımında kronolojik; çok başlıklı uyuşmazlıkta olgusal gruplama. Ayrıntı:
`references/anlatim.md`.

### 3. Araştır
Tablodaki her norm için `madde_getir`, gerekiyorsa her vakıa grubu için `ictihat_ara` → `karar_getir`
(alıntı yapılacaksa tam metin). Görevli daireyi ve güncel kararı `hukuki-arastirma`'daki gibi bul. Aleyhe güncel
karar çıkarsa dilekçeye koymasan da kullanıcıya bildir.
- **Normun bütün unsurları.** Dayandığın maddeyi unsurlarına ayır (kim, hangi koşulla, hangi sürede, hangi
  sonuçla) ve her unsuru bir vakıa ve delille karşıla. Karşılanmayan unsur varsa ya o vakıayı ekle ya başka bir
  dayanağa geç. Örnek: TTK m.446/1-b toplantıya katılmayan ortağa, çağrı usulsüzlüğünün **kararın alınmasında
  etkili olduğunu** ileri sürme şartıyla dava hakkı verir; etkililik ayrıca gösterilmezse dayanak eksik kalır.
- **Mülga madde ve geçiş hükmü.** `madde_getir` sonucu `mulga` doluysa maddeyi hemen bırakma: dava, işlem ya da
  hak kaldırma tarihinden önce doğmuşsa eski hüküm uygulanabilir. `uyari`daki adımlarla kaldıran kanunun ve bu
  kanunun geçici maddelerini oku. Derdest bir dosyada karşı tarafın ya da müvekkilin dayandığı mülga hükmü
  sessizce düşürme; geçiş durumunu açıklayarak savun veya kullanıcıya sor.
- Alt madde ve ek/geçici madde de çekilebilir: `madde_getir("TTK", "5/A")`, `madde_getir("İŞK", "geçici 1")`.

### 4. Yaz: işaretleme dili
Metni aşağıdaki sade işaretlemeyle yaz. `dilekce_kaydet` bunu UDF ve DOCX biçimine çevirir; biçimi elle verme.

```
# İSTANBUL ASLİYE HUKUK MAHKEMESİNE        ← makam (ortalı, kalın, 14 punto); birden çok satır olabilir

DOSYA NO        : [ESAS NO]                ← ETİKET : değer (etiket tümü BÜYÜK HARF)
DAVACILAR       : 1. [DAVACI 1 AD SOYAD]
                  2. [DAVACI 2 AD SOYAD]   ← girintili satır = değer sütununda devam
DAVA KONUSU     : … davasıdır.
DAVA DEĞERİ     : [TUTAR] TL (fazlaya ilişkin haklar saklıdır)

## AÇIKLAMALAR                             ← bölüm başlığı (ortalı, kalın)

### I. Taşınmazın Mülkiyet Durumu          ← Romen rakamlı ara başlık (sola yaslı, kalın)

Taraflar … tarihinden beri …               ← düz paragraf (veriler)

1. **Vurucu ilk cümle.** Vakıa…            ← numaralı vakıa (numara kendiliğinden kalın)
   Delil… (EK-1). Norm (TMK m.…). Yargı.   ← girintili satır = aynı vakıanın yeni paragrafı

a) Alt olgu,                               ← vakıanın altındaki a) b) maddeleri bir kademe içeride
b) Alt olgu.

### II. …                                  ← her ara başlıkta numara yeniden 1'den başlar

> "Karardan aynen alıntı…"                 ← blok alıntı (iki yandan girintili)

## İHTİYATİ TEDBİR TALEBİ                  ← varsa ayrı bölüm (kendi zinciriyle)

DELİLLER        : 1. …
CELBİ İSTENEN BELGELER : 1. … (… Müdürlüğünden)
HUKUKİ SEBEPLER : TMK m.…, HMK m.…
SONUÇ VE İSTEM  : Yukarıda açıklanan nedenlerle;

1. … konulmasına,                          ← her talep ayrı numara, virgülle biter
2. … tesciline,

karar verilmesini vekil olarak talep ederim.

>> [TARİH]                                 ← sağ blok (tarih, imza)
>> Davacılar Vekili
>> Av. [VEKİL AD SOYAD]

EKLER:
EK-1: … (1 sayfa)
```
- Açıklamalar kısa ise ara başlık gerekmez; düz numaralı vakıalar yeterlidir. Birden çok uyuşmazlık
  başlığı (mülkiyet, sözleşme, değer, tedbir) varsa **olgusal sıralama** için `### I.`, `### II.` kullan.
- `**kalın**`, `*italik*`: yalnızca gerçekten kritik **kısa** ifadelerde kullanılır. Metin içinde büyük harfle
  paragraf yazılmaz.
- Boş satır paragrafı bitirir. Uzun bir satırı bölmek gerekmez. Sayfa numarası dosyaya kendiliğinden eklenir.

Bölüm bölüm kurallar `references/bolumler.md`'de, türe özgü şablonlar `references/turler/` klasöründedir.
Yazmadan önce türün dosyasını oku:

| Tür | Dosya | `tur` |
|---|---|---|
| Dava dilekçesi | `turler/dava.md` | `dava` |
| Cevap dilekçesi | `turler/cevap.md` | `cevap` |
| Cevaba cevap / ikinci cevap | `turler/cevaba-cevap.md` | `cevaba_cevap` |
| İstinaf | `turler/istinaf.md` | `istinaf` |
| Temyiz | `turler/temyiz.md` | `temyiz` |
| Bilirkişi raporuna itiraz, ara karar, beyan, ıslah | `turler/beyan-itiraz.md` | `beyan` / `itiraz` |
| İdari dava (iptal, tam yargı, vergi) | `turler/idari-dava.md` | `idari_dava` |
| Ceza: şikâyet, itiraz, savunma | `turler/ceza.md` | `ceza` |
| İhtarname | `turler/ihtarname.md` | `ihtarname` |

Kapsam dışı (istenirse genel kurallarla yaz, `tur="diger"`): icra takibi, arabuluculuk başvurusu, AYM bireysel
başvuru formu.

### 5. Denetle: `dilekce_denetle(metin, tur)`
- `hata` bulguları düzeltilmeden teslim edilmez. `uyari` bulguları öneridir: yerindeyse düzelt; olay ya da
  kullanıcının üslubu farklısını gerektiriyorsa bırak ve teslimde tek cümleyle belirt. `YZ-` ile başlayan
  uyarıları (yapay zekâ kalıpları) ise her zaman düzelt.
- Düzelt ve yeniden denetle, en çok 3 tur. Kural kodlarının açıklaması `references/uslup.md` ve
  `references/bolumler.md`'dedir.
- Denetleyici biçimsel kuralları yakalar. Hukuki doğruluğu denetlemez. Bu sende kalır.

### 6. Öz-okuma (denetleyicinin göremediği)
- Her vakıada **Vakıa → Delil → Norm → Yargı** zinciri tam mı? İspatlanamayan vakıa çıkarıldı mı?
- Sonuç ve istem, hâkimin hüküm fıkrasına **aynen** alabileceği kadar net mi? İçinde gerekçe var mı?
- Talepler rakamlı ve eksiksiz mi? Tutar, faiz türü ve başlangıcı, tazminat oranı **ve tutarı**, davanın
  doğal yan istemleri (ör. genel kurul kararının iptalinde ilan ve tescil, TTK m.448/450 kapsamında).
- Görülmekte olan davada önceki dilekçelerdeki itiraz ve def'ilerin hepsi korundu mu?
- Dayanılan her normun bütün unsurları vakıa ve delille karşılandı mı? Belgeler arası çelişki ve temsil
  ayrıntıları kullanıldı mı?
- Gereksiz alıntı, gereksiz vakıa, gereksiz kelime var mı? ("Dilekçeye net yararı olmayan her şeyin net zararı
  vardır.")
- Üslup: kişiselleştirme ("bizden", "mallarımız"), karşı vekile saldırı, uyuşmazlıkla bağlantısız isnat (TCK
  m.128)?
- Künyeler `atif` ile birebir mi? Alıntılar aynen mi?

### 7. Teslim
Kısa istekte yalnız 1, 3 ve 5 yeterlidir.
1. **Dilekçe metni** (işaretlemeli, kopyalanabilir).
2. **Kullanılan kaynaklar** tablosu: atıf · kaynak linki · dilekçedeki yeri (vakıa no).
3. **Eksik bilgiler**: yer tutucuların listesi.
4. **Avukatın kontrol listesi:** süre (madde ve son gün hesabı için tebliğ tarihi), harç ve dava değeri,
   görevli/yetkili mahkeme, dava şartları (arabuluculuk vb.), vekâletname eki, aleyhe içtihat.
5. **Dosya:** `dilekce_kaydet(metin, dosya_yolu, bicim)`. Biçim kullanıcı istemezse `"ikisi"`, UYAP'a yüklenecekse
   `"udf"`, karşı tarafa veya müvekkile gönderilecekse `"docx"`. Dönen dosya yollarını ver. UDF, UYAP Doküman
   Editörü'nde açılıp gerçek bilgilerle tamamlanır ve e-imzayla imzalanır. Araç imza atmaz.
6. Öneri: "Mümkünse bir gün bekletip yüksek sesle okuyun; önemli dilekçede bir meslektaşa okutun."

## Önceki savunmalara sadakat
Görülmekte olan davada (beyan, bilirkişi raporuna itiraz, cevaba cevap, ikinci cevap, istinaf, temyiz) müvekkilin
önceki dilekçelerinde ileri sürdüğü **her** itiraz, def'i ve talep korunur:
- Dava şartı ve ilk itirazlar, zamanaşımı ve hak düşürücü süre def'ileri, hukuki yarar ve dava türü itirazları
  (ör. belirsiz alacak, kısmi dava), takas/mahsup, delil itirazları önceki dilekçeden tek tek listelenir.
- Hepsi açıkça anılarak "aynen tekrar edilir, muhafaza edilir" denir; esasa dair yeni beyan bunların **yanında**
  yazılır, yerine değil. Hiçbiri sessizce düşürülmez, kapsamı daraltılmaz.
- Önceki bir itirazın artık savunulamayacağını düşünüyorsan (mülga norm, değişen içtihat) onu kendiliğinden
  çıkarma: geçiş durumunu araştır, dilekçede koru ve kullanıcıya sor.

## Var olan bir dilekçeyi düzeltme veya denetleme
Kullanıcının metnini işaretlemeye çevir (başlık `# `, etiketler `ETİKET : `, vakıalar `1. `, imza `>> `).
Ardından `dilekce_denetle` çalıştır, bulguları satır numarasıyla ve önerilen düzeltmeyle göster. Kullanıcı
isterse düzeltilmiş metni yaz ve kaydet. Dilekçedeki bilgileri olduğu gibi koru; maskeleme yalnız kullanıcı
isterse yapılır.

## Referanslar
- `references/bolumler.md`: 9 bölüm (makam, taraflar, konu, açıklamalar, deliller, hukuki sebepler, sonuç,
  imza, ekler), doğru/yanlış örneklerle
- `references/anlatim.md`: yapısal teknikler, anlatım teknikleri, tasım (altlama) ve vakıa zinciri
- `references/dil.md`: hukuk dili, yapay zekâ kalıpları ve yerlerine yazılacaklar
- `references/uslup.md`: gereksiz kelime listesi, kişiselleştirme, meslektaşa saygı, TCK m.128, vurgu
- `references/atif-alinti.md`: künye, doğrudan ve dolaylı alıntı, dipnot, dilekçe ve rapora atıf biçimleri
- `references/bicim.md`: tipografi ve UDF/DOCX çıktısı

Kaynak: Av. Ufuk Tekin, "Dilekçe Yazım Teknikleri", TBB Eğitim Merkezi (TBB TV), ve *Bir Dilekçenin Anatomisi*.
