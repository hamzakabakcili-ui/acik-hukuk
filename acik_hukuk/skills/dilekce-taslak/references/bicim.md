# Biçim (tipografi) ve dosya çıktısı

Amaç, muhatabı en az yoran biçimdir. `dilekce_kaydet` aşağıdaki biçimi **kendisi** uygular. Metinde biçim
komutu verilmez.

| Öge | Değer |
|---|---|
| Yazı tipi | Times New Roman (tırnaklı) |
| Punto | Metin 12, makam başlığı 14 |
| Satır aralığı | 1,5 |
| Kenar boşlukları | Üst, sağ ve alt 2,5 cm; sol 3,5 cm (fiziki dosyada delgeç payı). UYAP editörünün varsayılan dar kenarları kullanılmaz. |
| Hizalama | Gövde iki yana yaslı; başlık ortalı; etiketler sola yaslı ve iki nokta hizalı |
| Paragraflar | Aralarında boşluk; başlıktan sonra 2–3 satır boşluk |
| Etiketler | "DAVACI  :  değer". Taşan değer satırları iki nokta hizasından devam eder. |
| İmza bloğu | Sağ yarıda, ortalı |
| Bölüm başlığı (`## AÇIKLAMALAR`) | Ortalı, kalın, 12 punto, önünde boşluk |
| Ara başlık (`### I. …`) | Sola yaslı, kalın, Romen rakamlı |
| Vakıa numarası | Kalın ("**1.**"); alt maddeler (a, b) bir kademe içeride |
| Sayfa numarası | Altta ortada, yalnız sayfa no (UDF'de UYAP altbilgisi, DOCX'te PAGE alanı) |

## Dosya biçimleri
- **UDF** (`bicim="udf"`): UYAP Doküman Editörü'nün biçimidir (içinde `content.xml` bulunan bir ZIP). UYAP
  editöründe açılır, gerçek bilgiler eklenir, e-imzayla imzalanıp UYAP'a yüklenir. İmza dosyası bu araçla
  üretilmez.
- **DOCX** (`bicim="docx"`): Word ve LibreOffice ile açılır. Karşı tarafa ya da müvekkile gönderilecek, fiziki
  olarak verilecek dilekçeler için uygundur.
- **İkisi** (`bicim="ikisi"`, varsayılan) aynı adla iki dosya üretir.
- Göreli bir `dosya_yolu` verilirse dosya `~/Documents/Dilekceler/` altına yazılır. Uzantı verilmesi gerekmez.

## Fiziki dilekçe (UYAP dışı)
Antetli kâğıt, göz yormayan bir renkte (kırmızı değil) olmalıdır. Antet en fazla yaklaşık 5 cm yer kaplar
(reklam yasağı). Ana başlık sayfanın yaklaşık 7,5 cm aşağısından başlar.
