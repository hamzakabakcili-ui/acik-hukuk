# İstinaf dilekçesi (hukuk) — `tur="istinaf"`

Süre: ilamın tebliğinden itibaren **iki hafta** (HMK m.345, doğrulandı; özel kanun hükümleri saklıdır).
İçerik: HMK m.342/2: tarafların ve vekillerin kimliği, TCKN, kararı veren mahkeme ile kararın tarihi ve sayısı,
tebliğ tarihi, başvuru sebepleri ve gerekçesi, talep sonucu, imza. İstinaf edilebilir kararlar ve parasal sınır
için HMK m.341'e bakılır. Sınır her yıl yeniden değerlenir; `madde_getir` ile ve güncel ilanla kontrol edilir.

Dilekçe, **kararı veren mahkemeye** verilir.

İlk derecede ileri sürülen ve mahkemenin reddettiği ya da hiç incelemediği itiraz ve def'iler (zamanaşımı,
hukuki yarar, dava şartları) istinaf sebebi olarak ayrıca yazılır. İstinafta yeni vakıa ve delil kural olarak
ileri sürülemez (HMK m.357, `madde_getir` ile doğrula); bu yüzden ilk derecedeki savunma eksiksiz taşınır
(SKILL.md, "Önceki savunmalara sadakat").

```
# [İL] BÖLGE ADLİYE MAHKEMESİ BAŞKANLIĞINA
# Gönderilmek Üzere
# [İL] [N]. [MAHKEME] MAHKEMESİNE

DOSYA NO        : [YIL/NO] Esas, [YIL/NO] Karar
İSTİNAF EDEN DAVALI : [AD SOYAD] (TCKN: [TCKN])
                  [ADRES]
VEKİLİ          : Av. [VEKİL AD SOYAD]
                  [BÜRO ADRESİ]
KARŞI TARAF DAVACI : [AD SOYAD]
                  [ADRES]
İSTİNAF EDİLEN KARAR : [MAHKEME]'nin [TARİH] tarih ve [YIL/NO] E., [YIL/NO] K. sayılı kararı
TEBLİĞ TARİHİ   : [TARİH]
KONU            : İlk derece mahkemesi kararına karşı istinaf başvurumuzdur.

İSTİNAF SEBEPLERİ :

1. **Mahkeme, … delilini hiç değerlendirmemiştir.** …

2. **TBK m.… yanlış uygulanmıştır.** …

SONUÇ VE İSTEM  : İstinaf başvurumuzun kabulü ile [İL] [N]. [MAHKEME] Mahkemesinin [TARİH] tarih ve [YIL/NO] E., [YIL/NO] K. sayılı kararının kaldırılmasına ve davanın reddine karar verilmesini vekil olarak talep ederim.
>> [TARİH]
>> Saygılarımla,
>> İstinaf Eden Davalı [AD SOYAD] Vekili
>> Av. [VEKİL AD SOYAD]
```
- Bölge adliye mahkemesi, kamu düzenine aykırılık dışında **yalnız ileri sürülen sebeplerle** bağlıdır (HMK
  m.355). Bu yüzden her sebep ayrı numarayla ve kendi zinciriyle yazılır: kararın ilgili kısmı, hatanın ne olduğu,
  dosyadaki delil, norm ve doğru sonuç.
- Hata türleri: usul hatası (delil toplanmaması, hukuki dinlenilme hakkının ihlali), vakıanın yanlış tespiti, normun
  yanlış uygulanması.
- Duruşmalı inceleme isteniyorsa açıkça belirtilir.
- Kararın bir kısmı istinaf ediliyorsa, hangi hüküm fıkrasının istinaf edildiği yazılır.
