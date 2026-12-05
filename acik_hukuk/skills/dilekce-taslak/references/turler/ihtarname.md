# İhtarname — `tur="ihtarname"`

Mahkemeye değil, karşı tarafa yöneltilir ve noter aracılığıyla gönderilir. Makam başlığı olmaz (denetleyici bunu
bilir). Tacirler arasında temerrüde düşürme, fesih ve sözleşmeden dönme ihtarlarının noter, taahhütlü mektup,
telgraf veya güvenli elektronik imzalı KEP ile yapılması gerekir (TTK m.18/3, doğrulandı). Muaccel borçta borçlu,
alacaklının ihtarıyla temerrüde düşer (TBK m.117).

```
# İHTARNAME

KEŞİDECİ (İHTAR EDEN) : [AD SOYAD / UNVAN] (TCKN/VKN: [NO])
                  [ADRES]
VEKİLİ          : Av. [VEKİL AD SOYAD]
                  [BÜRO ADRESİ]
MUHATAP         : [AD SOYAD / UNVAN]
                  [ADRES]
KONU            : [TUTAR] TL kira alacağının ödenmesi ihtarıdır.

AÇIKLAMALAR     :

1. Muhatap ile müvekkil arasında [TARİH] başlangıç tarihli kira sözleşmesi bulunmaktadır.

2. Muhatap, [AY YIL] dönemine ait [TUTAR] TL kira bedelini ödememiştir.

SONUÇ           : Yukarıda gösterilen [TUTAR] TL'nin işbu ihtarnamenin tebliğinden itibaren [SÜRE] gün içinde [IBAN] numaralı hesaba ödenmesini; aksi hâlde [yasal yollara başvurulacağını / sözleşmenin feshedileceğini] ihtar ederim.

>> [TARİH]
>> Keşideci [AD SOYAD] Vekili
>> Av. [VEKİL AD SOYAD]
```
- İhtarnamede **süre** maddi hukuktan gelir ve hak doğurur. Örneğin kiracının temerrüdünde verilecek süre TBK
  m.315'e göre belirlenir. Süre `madde_getir` ile doğrulanmadan yazılmaz.
- Sonuç bölümünde "ihtar ederim" yazılır. "Arz ederim" yazılmaz.
- Gizlilik: IBAN ve kimlik numaraları yer tutucu olarak kalır.
