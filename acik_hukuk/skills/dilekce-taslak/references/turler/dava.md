# Dava dilekçesi — `tur="dava"`

İçerik: HMK m.119. Birinci fıkranın (a), (d), (e), (f) ve (g) bentleri dışındaki unsurlar eksikse hâkim bir
haftalık kesin süre verir; süresinde tamamlanmazsa dava açılmamış sayılır (HMK m.119/2, doğrulandı). (f) bendi
"iddia edilen her bir vakıanın hangi delillerle ispat edileceğini" ister. Vakıa–delil zinciri bu yüzden zorunludur. Dava dilekçesi davanın alın yazısıdır: taraflarca getirilme ilkesi ve iddianın genişletilmesi
yasağı nedeniyle vakıalar ve deliller baştan eksiksiz konur.

Yazmadan önce kontrol et (kullanıcıya sor ya da kontrol listesine yaz):
- Görevli ve yetkili mahkeme
- Dava şartı arabuluculuk (ticari: TTK m.5/A, iş: 7036 s.K. m.3, tüketici: 6502 s.K. m.73/A; `madde_getir` ile doğrula)
- Hak düşürücü süre ve zamanaşımı (ör. TMK m.161: öğrenmeden itibaren 6 ay, her hâlde 5 yıl)
- Dava değeri ve harç; kısmi dava mı? Yeni davada belirsiz alacak davası açılmaz: HMK m.107, 16.07.2026'da
  7589 s.K. ile yürürlükten kaldırıldı; kısmi davada talep HMK m.109/4 ile bir kez artırılabilir (`madde_getir`
  ile doğrula). Bu not yalnız **yeni** dava içindir: 16.07.2026'dan önce açılmış belirsiz alacak davalarında
  ve bu davalara verilen beyanlarda geçiş durumu araştırılır (SKILL.md, "Mülga madde ve geçiş hükmü"); taraflardan
  birinin m.107'ye dayanan itiraz ya da savunması kendiliğinden düşürülmez.
- İhtiyati tedbir veya ihtiyati haciz talebi var mı?

```
# [İL] [GÖREVLİ] MAHKEMESİNE
# İHTİYATİ TEDBİR TALEPLİDİR

DAVACILAR       : 1. [DAVACI 1 AD SOYAD] (TCKN: [TCKN])
                  2. [DAVACI 2 AD SOYAD] (TCKN: [TCKN])
VEKİLİ          : Av. [VEKİL AD SOYAD]
                  [BÜRO ADRESİ]
DAVALI          : [DAVALI AD SOYAD / UNVAN]
                  [ADRES]
DAVA KONUSU     : [Tür] davasıdır.
DAVA DEĞERİ     : [TUTAR] TL (fazlaya ilişkin haklar saklıdır)

## AÇIKLAMALAR

### I. [Birinci uyuşmazlık başlığı]

[Veriler: tarafların ilişkisi, temel tarih.]

1. **[Vurucu ilk cümle.]** [Vakıa.]
   [Delil (EK-1).] [Norm: … m.….] [Yargı.]

2. [Vakıa.] Kayıtlarda şunlar görülmektedir:

a) [alt olgu],
b) [alt olgu].

### II. [İkinci uyuşmazlık başlığı]

1. …

## İHTİYATİ TEDBİR TALEBİ

[Telafisi güç zarar ve yaklaşık ispat: vakıa, delil, HMK m.389.]

DELİLLER        : 1. [Belge] (EK-1)
                  2. Tanık: [AD SOYAD], [ADRES]
                  3. Keşif, bilirkişi incelemesi
CELBİ İSTENEN BELGELER : 1. [Belge] ([KURUM]'dan)
HUKUKİ SEBEPLER : [Kanun m.…/…], HMK m.119, m.389
SONUÇ VE İSTEM  : Yukarıda açıklanan nedenlerle;

1. [Tedbir talebi] ihtiyati tedbir konulmasına,
2. Davanın kabulü ile [hüküm fıkrasına aynen alınabilecek talep],

karar verilmesini vekil olarak talep ederim.

>> [TARİH]
>> Saygılarımla,
>> Davacılar Vekili
>> Av. [VEKİL AD SOYAD]

EKLER:
EK-1: …
EK-2: Vekâletname
```
- Kısa ve tek konulu davada `### I.` ara başlıkları ve tedbir bölümü çıkarılır; düz numaralı vakıalar yeterlidir.
- Tedbir yoksa `# İHTİYATİ TEDBİR TALEPLİDİR` satırı, `## İHTİYATİ TEDBİR TALEBİ` bölümü ve 1. bent silinir.
- Para alacağında sonuç bendi: tutar, faiz türü, faizin başlangıç tarihi ve kime ödeneceği.
