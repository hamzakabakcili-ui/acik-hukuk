# acik-hukuk

Codex'e (ve Claude'a) **Türk içtihatı ve mevzuatı** araması kazandıran ücretsiz, açık kaynak paket.

- **İçtihat:** Yargıtay, Danıştay, Bölge Adliye (istinaf), ilk derece hukuk mahkemeleri, kanun yararına
  bozma, Uyuşmazlık Mahkemesi, Anayasa Mahkemesi (bireysel başvuru + norm denetimi)
- **Filtreler:** daire ("3 HD", "HGK", "İDDK", "İstanbul BAM 16. HD"), karar tarihi aralığı, en yeni önce sıralama
- **Mevzuat:** mevzuat.gov.tr'deki güncel metinler, madde madde: kanunlar, yönetmelikler, tebliğler,
  Cumhurbaşkanlığı kararnameleri/yönetmelikleri/genelgeleri, KHK'ler, tüzükler
- **Skill'ler:** `hukuki-arastirma` (künyesi doğrulanmış araştırma notu), `dilekce-taslak` (dilekçe yazımı)
- **Dilekçe:** Av. Ufuk Tekin'in "dilekçenin anatomisi" yöntemine göre yazar, 30'u aşkın kuralla denetler (hukuk dili ve yapay zekâ kalıpları dahil),
  **UYAP (.udf)** ve/veya **Word (.docx)** olarak kaydeder

Kararlar ve maddeler **resmî kaynaktan** çekilir; yapay zekânın karar numarası uydurmaması için
künye her zaman araç çıktısından alınır. Her şey sizin bilgisayarınızda çalışır, ek ücret yoktur
(Codex, ChatGPT aboneliğinize dahildir).

> ⚠️ **Müvekkil gizliliği:** Codex'e yazdığınız ve yüklediğiniz her şey OpenAI'ın sunucularına gider.
> Hangi müvekkil bilgisini paylaşacağınıza Avukatlık Kanunu m.36 (sır saklama) ve KVKK'yı gözeterek
> siz karar verirsiniz. Belge yüklerseniz dilekçe oradaki gerçek bilgilerle doldurulur; bilgileri
> maskeli verirseniz ("Müvekkil A", "davalı şirket") maske olduğu gibi korunur.

---

## Kurulum (bir kez, ~3 dakika)

Önce **Codex masaüstü uygulaması** kurulu ve ChatGPT hesabınızla giriş yapılmış olmalı.
İki yol var; ikisi de aynı sonucu verir ve internet bağlantısı gerekir.

### En kolay yol: tek satır

**Windows:** Başlat menüsüne **PowerShell** yazıp açın, aşağıdaki satırı yapıştırın (sağ tık) ve **Enter**'a basın:

```powershell
irm https://raw.githubusercontent.com/hamzakabakcili-ui/acik-hukuk/main/kurulum/windows.ps1 | iex
```

**Mac:** **Terminal**'i açın (⌘ + Boşluk → "Terminal"), şunu yapıştırıp **Enter**'a basın:

```bash
curl -LsSf https://raw.githubusercontent.com/hamzakabakcili-ui/acik-hukuk/main/kurulum/mac.sh | bash
```

Sonunda `✓ Mevzuat` ve `✓ Yargıtay` satırlarını görmelisiniz. Ardından **Codex uygulamasını tamamen
kapatıp yeniden açın** (Windows'ta sağ alttaki simge tepsisinden de çıkın; Mac'te ⌘ + Q).

### Alternatif: zip dosyasıyla

[Zip'i indirin](https://github.com/hamzakabakcili-ui/acik-hukuk/archive/refs/heads/main.zip) (ya da size gönderilen `acik-hukuk-<sürüm>.zip`'i kullanın).

#### Windows

1. Zip dosyasına sağ tıklayın → **Tümünü ayıkla…** → **Ayıkla**. (Zip'in içinden doğrudan çalıştırmayın.)
2. Açılan klasörde **`Windows-Kur.bat`** dosyasına çift tıklayın.
   - "Windows bilgisayarınızı korudu" uyarısı çıkarsa: **Ek bilgi** → **Yine de çalıştır**.
3. Siyah pencerede kurulum ilerler; sonunda `✓ Mevzuat` ve `✓ Yargıtay` satırlarını görmelisiniz. Bir tuşa basıp kapatın.
4. **Codex uygulamasını tamamen kapatın** (sağ alttaki simge tepsisinden de çıkın) ve yeniden açın.

Kurulumdan sonra zip ve klasör silinebilir.

#### Mac

1. Zip dosyasına çift tıklayın; klasör açılır.
2. Klasördeki **`Mac-Kur.command`** dosyasına **sağ tıklayın → Aç → Aç**. (İlk seferde çift tık yerine sağ tık gerekir.)
   - Hâlâ açılmazsa Terminal'i açın, `bash ` yazıp (sonunda boşluk) `kurulum/mac.sh` dosyasını pencereye sürükleyin, Enter'a basın.
3. Codex uygulamasından **çıkın** (⌘ + Q) ve yeniden açın.

### Çalıştığını kontrol edin

Codex'te yeni bir sohbet açıp şunu yazın:

> Kira tespit davasında hakkaniyet indirimi hakkında Yargıtay kararları bul, TBK m.344'ü de getir.

Codex `acik-hukuk` araçlarını kullanmak için izin isteyebilir; izin verin. Ayarlar → MCP
bölümünde `acik-hukuk` görünmelidir.

---

## Kullanım örnekleri

- "İşe iade davasında geçerli fesih — performans düşüklüğü konusunda son Yargıtay kararlarını araştır."
- "Bu olaya göre bir itirazın iptali dava dilekçesi taslağı hazırla: …" (bilgileri maskeleyin)
- "Danıştay'ın imar para cezalarında savunma alınmaması hakkındaki kararlarını bul."
- "TMK m.166'yı ve evlilik birliğinin temelinden sarsılması hakkında 3 güncel karar getir."
- "Yargıtay 9. HD'nin 2025'ten bu yana fazla mesai ispatı hakkındaki kararlarını en yeniden başlayarak listele."
- "İş Sağlığı ve Güvenliği Risk Değerlendirmesi Yönetmeliği'nin 4. maddesini getir."
- "İstanbul BAM 16. HD'nin kira tespitinde hakkaniyet indirimi kararlarına bak."

## Dilekçe yazımı

`dilekce-taslak` skill'i dilekçeyi şu sırayla hazırlar: eksik bilgileri sorar → her vakıa için
**Vakıa · Delil · Norm · Talep** tablosu çıkarır → içtihat ve mevzuatı araçlarla doğrular → yazar →
`dilekce_denetle` ile denetler ve düzeltir → kaynak tablosu, eksik bilgiler ve avukat kontrol listesiyle
teslim eder → `dilekce_kaydet` ile dosyaya yazar.

- **Türler:** dava, cevap, cevaba cevap / ikinci cevap, istinaf, temyiz, bilirkişi raporuna itiraz ve
  diğer beyanlar, idari dava (iptal, tam yargı, vergi), ceza (şikâyet, itiraz, istinaf), ihtarname.
- **Denetim (`dilekce_denetle`):** HMK m.119, 129, 342 ve 364'teki zorunlu bölümler; makam başlığı
  ("Sayın", "Nöbetçi", "Hakimliği", kesme işareti); yalnız taraf sıfatı; "bu ne dilekçesi?" konusu;
  vakıa numarası; madde düzeyinde hukuki sebep; sonuçta "arz" ve gerekçe; "bizden"
  gibi kişiselleştirme; karşı vekile saldırı ve TCK m.128; künyesiz "yerleşik içtihat"; gereksiz kelime;
  aşırı vurgu ve büyük harf; yapay zekâ kalıpları ("önemle belirtmek gerekir ki", "kritik öneme sahiptir",
  retorik soru, uzun tire). Her bulgu satır numarası, alıntı ve düzeltme önerisiyle döner. Yalnız üç kural
  teslimi engeller (zorunlu bölüm eksikliği, künyesiz içtihat iddiası, karşı vekile saldırı); üslup kuralları
  uyarıdır ve büronun kendi üslubuna göre bırakılabilir.
- **Biçim (`dilekce_kaydet`):** Times New Roman 12 (başlık 14), 1,5 satır aralığı, kenarlar 2,5 cm
  (sol 3,5 cm), iki nokta hizalı etiketler, ortalı bölüm başlıkları (`## AÇIKLAMALAR`), Romen rakamlı ara
  başlıklar (`### I.`), kalın vakıa numaraları ve alt ortada sayfa numarası. Dosyalar varsayılan olarak `Belgeler/Dilekceler/` klasörüne
  yazılır. UDF dosyası UYAP Doküman Editörü'nde açılıp gerçek bilgilerle tamamlanır ve e-imzayla
  imzalanır; araç imza atmaz.
- **Örnek:** "Bu olaya göre kiracı vekili olarak cevap dilekçesi yaz, UDF olarak kaydet: …"
  Örnek çıktılar: [tests/ornekler/](tests/ornekler/).

## Güncelleme

Kurulum satırını (ya da yeni zip'teki kurulum dosyasını) tekrar çalıştırın; en son sürüm eski sürümün üzerine kurulur, ayarlar yenilenir.

## Kaldırma

```bash
acik-hukuk kaldir
uv tool uninstall acik-hukuk
```

(Windows'ta komut bulunamazsa önce `$env:Path = "$env:USERPROFILE\.local\bin;$env:Path"` yazın.)

---

## Sorun giderme

| Sorun | Çözüm |
|---|---|
| Codex araçları görmüyor | Uygulamayı tamamen kapatıp açın. Hâlâ yoksa kurulum dosyasını yeniden çalıştırın. |
| Codex açılışta takılıyor | `~/.codex/config.toml` bozulmuş olabilir. Aynı klasördeki `config.toml.yedek-…` dosyasını geri koyun. |
| "Erişim durdu / captcha" hatası | Resmî site geçici olarak sınırlamıştır; birkaç dakika bekleyin. Sunucu kasıtlı olarak tekrar denemez. |
| Windows'ta "running scripts is disabled" | Satırın başına şunu ekleyin: `Set-ExecutionPolicy -Scope Process Bypass;` |
| Pencere açılıp hemen kapanıyor (Windows) | Zip'i önce "Tümünü ayıkla" ile açtığınızdan emin olun. |
| Codex WSL modunda çalışıyor (Windows) | Kurulumu WSL terminalinde `bash kurulum/mac.sh` ile yapın. |

## Bilinen sınırlar (Aralık 2026)

- Yargıtay, Danıştay, BAM ve ilk derece kararları Adalet Bakanlığı'nın **Bedesten** servisinden
  (mevzuat.adalet.gov.tr) gelir. Servis kısa sürede çok istek gelince birkaç saniye bekletir;
  araç bunu kendisi yönetir (20 saniyede en çok 5 istek; sınır aşılırsa sunucunun söylediği
  süre kadar bekleyip bir kez yeniden dener). Yoğun araştırmada yanıtlar bu yüzden yavaşlayabilir.
- karararama.danistay.gov.tr ve emsal.uyap.gov.tr otomatik istekleri engellediği için kullanılmaz;
  aynı kararlar Bedesten'de bulunur. Ceza ve idare istinaf / ilk derece kararları Bedesten'de yoktur.
- Mevzuat **güncel** metindir; olay tarihindeki eski hâli için mevzuat.gov.tr'deki değişiklik geçmişine bakın.

## Zip paketini hazırlamak (bakımcı için)

```bash
./paketle.sh        # dist/acik-hukuk-<sürüm>.zip üretir
```

Geliştirici kurulumu: `uv tool install git+https://github.com/hamzakabakcili-ui/acik-hukuk && acik-hukuk kur`

## Teknik ayrıntılar

- Kurulum `uv` ile `acik-hukuk` programını kurar, `~/.codex/config.toml`'a `[mcp_servers.acik-hukuk]`
  bloğunu (önce yedek alarak) yazar ve skill'leri `~/.agents/skills/` altına kopyalar.
  `~/.claude` klasörü varsa skill'ler `~/.claude/skills/` altına da kopyalanır.
- Komutlar: `acik-hukuk kur | kaldir | dene | sunucu`.
- Araçlar: `ictihat_ara` (mahkeme, daire, tarih, sıralama filtreli), `karar_getir` (tam metin ya da
  `odak` ile yalnız ilgili paragraflar), `madde_getir` ("5/A", "geçici 1", "ek 2" de olur; mülga
  maddede geçiş hükmü uyarısı verir), `mevzuat_ara`, `kanun_metni_getir`,
  `bilinen_kanunlar`, `dilekce_denetle`, `dilekce_kaydet`. Uzun metinler ~12.000 karakterlik parçalar hâlinde döner (token tasarrufu).
- Testler: `pytest tests/` (ağsız) ve `python tests/canli_mcp.py` (gerçek sitelerle uçtan uca, ~1 dk).
- Kaynak sitelere saniyede en çok bir istek gönderilir; sunucu kendini User-Agent ile tanıtır.

## Teşekkür ve lisans

Kaynak sitelere bağlanan kod, Aydın Can Polatkan'ın
[turk-hukuku-ictihat-mcp](https://github.com/aydincan/turk-hukuku-ictihat-mcp) ve
[turk-hukuku-mevzuat-mcp](https://github.com/aydincan/turk-hukuku-mevzuat-mcp) projelerinden
alınmıştır (MIT). Dilekçe yöntemi Av. Ufuk Tekin'in TBB Eğitim Merkezi'ndeki "Dilekçe Yazım
Teknikleri" eğitimine ve *Bir Dilekçenin Anatomisi* kitabına dayanır. Ayrıntı: [NOTICE.md](NOTICE.md).
Lisans: MIT.

## Sorumluluk reddi

Bu araç hukuki danışmanlık değildir. Çıktılar avukat tarafından kontrol edilmelidir: künyeleri
resmî sitelerden teyit edin, kararların kesinleşme/bozma durumunu ve mevzuatın olay tarihindeki
hâlini kontrol edin. Yazılım "olduğu gibi" sunulur. Ayrıntı: [SORUMLULUK-REDDI.md](SORUMLULUK-REDDI.md).
