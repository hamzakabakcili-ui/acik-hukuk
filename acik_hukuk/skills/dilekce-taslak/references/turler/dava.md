# Dava dilekçesi — `tur="dava"`

İçerik: HMK m.119. Birinci fıkranın (a), (d), (e), (f) ve (g) bentleri dışındaki unsurlar eksikse hâkim bir
haftalık kesin süre verir; süresinde tamamlanmazsa dava açılmamış sayılır (HMK m.119/2, doğrulandı). (f) bendi
"iddia edilen her bir vakıanın hangi delillerle ispat edileceğini" ister. Vakıa–delil zinciri bu yüzden zorunludur. Dava dilekçesi davanın alın yazısıdır: taraflarca getirilme ilkesi ve iddianın genişletilmesi
yasağı nedeniyle vakıalar ve deliller baştan eksiksiz konur.

Yazmadan önce kontrol et (kullanıcıya sor ya da kontrol listesine yaz):
- Görevli ve yetkili mahkeme
- Dava şartı arabuluculuk (ticari: TTK m.5/A, iş: 7036 s.K. m.3, tüketici: 6502 s.K. m.73/A; `madde_getir` ile doğrula)
- Hak düşürücü süre ve zamanaşımı (ör. TMK m.161: öğrenmeden itibaren 6 ay, her hâlde 5 yıl)
- Dava değeri ve harç; kısmi dava mı? (HMK m.107 belirsiz alacak davası 16.07.2026'da 7589 s.K. ile yürürlükten kaldırılmıştır; eski şablonları kullanma.)
- İhtiyati tedbir veya ihtiyati haciz talebi var mı?

```
# [İL] [GÖREVLİ] MAHKEMESİNE

DAVACI          : [DAVACI AD SOYAD] (TCKN: [TCKN])
                  [ADRES]
VEKİLİ          : Av. [VEKİL AD SOYAD]
                  [BÜRO ADRESİ]
DAVALI          : [DAVALI AD SOYAD / UNVAN]
                  [ADRES]
DAVANIN KONUSU  : [Tür] davasıdır. (Dava değeri: [TUTAR] TL)

AÇIKLAMALAR     :

[Veriler: tarafların ilişkisi, temel tarih.]

1. **[Vurucu ilk cümle.]** [Vakıa.]
   [Delil (EK-1).] [Norm: … m.….] [Yargı.]

2. …

DELİLLER        : 1. [Belge] (EK-1)
                  2. Tanık: [AD SOYAD], [ADRES]
                  3. [Getirtilecek kayıt] ([KURUM]'dan getirtilmelidir)
HUKUKİ SEBEPLER : [Kanun m.…/…], HMK m.119
SONUÇ VE İSTEM  : Davamızın kabulü ile [hüküm fıkrasına aynen alınabilecek talep] karar verilmesini vekil olarak talep ederim.

>> [TARİH]
>> Saygılarımla,
>> Davacı [AD SOYAD] Vekili
>> Av. [VEKİL AD SOYAD]

EKLER:
EK-1: …
EK-2: Vekâletname
```
- İhtiyati tedbir talebi varsa başlığın altına `# İHTİYATİ TEDBİR TALEPLİDİR` satırı eklenir. Tedbir, açıklamalarda
  ayrı numaralı bir vakıa olarak kendi zinciriyle (HMK m.389–390) yazılır ve sonuçta ayrı bir bent olur.
- Para alacağında sonuç bendi: tutar, faiz türü, faizin başlangıç tarihi ve kime ödeneceği.
