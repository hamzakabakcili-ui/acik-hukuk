"""Ağ gerektirmeyen birim testleri: girdi normalleştirme, odak, parçalama, hız sınırı."""
import time

import pytest

from acik_hukuk import bedesten, server


@pytest.mark.parametrize("girdi,mahkeme,beklenen", [
    ("3 HD", "yargitay", "3. Hukuk Dairesi"),
    ("3. hd", "yargitay", "3. Hukuk Dairesi"),
    ("12 CD", "yargitay", "12. Ceza Dairesi"),
    ("3. Hukuk Dairesi", "yargitay", "3. Hukuk Dairesi"),
    ("HGK", "yargitay", "Hukuk Genel Kurulu"),
    ("cgk", "yargitay", "Ceza Genel Kurulu"),
    ("6", "danistay", "6. Daire"),
    ("6. D", "danistay", "6. Daire"),
    ("İDDK", "danistay", "İdare Dava Daireleri Kurulu"),
    ("VDDK", "danistay", "Vergi Dava Daireleri Kurulu"),
    ("İstanbul BAM 16. HD", "bam", "İstanbul Bölge Adliye Mahkemesi 16. Hukuk Dairesi"),
    ("Ankara Bölge Adliye Mahkemesi 23. Hukuk Dairesi", "bam", "Ankara Bölge Adliye Mahkemesi 23. Hukuk Dairesi"),
    (None, "yargitay", None),
    ("  ", "yargitay", None),
])
def test_daire_adi(girdi, mahkeme, beklenen):
    assert bedesten.daire_adi(girdi, mahkeme) == beklenen


def test_belirsiz_daire():
    with pytest.raises(ValueError):
        bedesten.daire_adi("3", "yargitay")


@pytest.mark.parametrize("girdi,son,beklenen", [
    ("2024", False, "2024-01-01T00:00:00.000Z"),
    ("2024", True, "2024-12-31T23:59:59.999Z"),
    ("2024-02", True, "2024-02-29T23:59:59.999Z"),
    ("2024-03-15", False, "2024-03-15T00:00:00.000Z"),
    ("15.03.2024", True, "2024-03-15T23:59:59.999Z"),
    (None, False, None),
])
def test_tarih_iso(girdi, son, beklenen):
    assert bedesten.tarih_iso(girdi, son=son) == beklenen


def test_tarih_hatali():
    with pytest.raises(ValueError):
        bedesten.tarih_iso("geçen yıl")


@pytest.mark.parametrize("girdi,beklenen", [
    ("Yargıtay", "yargitay"), ("idari", "danistay"), ("DANIŞTAY", "danistay"), ("emsal", "bam"),
    ("istinaf", "bam"), ("ilk derece", "ilk_derece"), ("AYM", "anayasa"), ("norm denetimi", "norm"),
    ("adli", "adli"), (None, "yargitay"),
])
def test_mahkeme_takma_adlari(girdi, beklenen):
    assert server._mahkeme(girdi) == beklenen


def test_bilinmeyen_mahkeme():
    with pytest.raises(ValueError):
        server._mahkeme("sayıştay")


def test_sonuc_konu_ve_kesinlesme():
    k = {"documentId": 5, "birimAdi": "6. Daire", "esasNo": "2004/1", "kararNo": "2005/2",
         "kararTarihiStr": "21.02.2005", "kesinlesmeDurumu": "İMAR KANUNU PARA CEZASI"}
    s = bedesten._sonuc("danistay", k)
    assert s["atif"] == "Danıştay 6. Daire, E.2004/1 K.2005/2, T.21.02.2005"
    assert s["konu"].startswith("İMAR") and "kesinlesme" not in s
    s = bedesten._sonuc("bam", {**k, "birimAdi": "İstanbul Bölge Adliye Mahkemesi 3. Hukuk Dairesi",
                                "kesinlesmeDurumu": "KESİNLEŞTİ"})
    assert s["atif"].startswith("İstanbul Bölge Adliye") and s["kesinlesme"] == "KESİNLEŞTİ"


METIN = "\n".join(["KÜNYE satırı", "MAHKEMESİ: X", "SAYISI: Y"] + [f"ilgisiz paragraf {i}" for i in range(40)]
                  + ["Burada hakkaniyet indirimi tartışılıyor."] + [f"dolgu {i}" for i in range(40)]
                  + ["HÜKÜM: BOZULMASINA"])


def test_odak_ilgili_paragraflari_secer():
    o = server._odakla({"metin": METIN, "id": "1"}, "hakkaniyet")
    assert "hakkaniyet indirimi" in o["metin"] and "KÜNYE" in o["metin"]
    assert "ilgisiz paragraf 10" not in o["metin"]
    assert "BOZULMASINA" in o["hukum_bolumu"]
    assert o["eslesen_paragraf"] == 1 and len(o["metin"]) < len(METIN)


def test_odak_turkce_harf_duyarsiz():
    o = server._odakla({"metin": METIN}, "HAKKANİYET")
    assert o.get("eslesen_paragraf") == 1


def test_odak_eslesme_yoksa_ilk_parca():
    o = server._odakla({"metin": METIN}, "zamanaşımı")
    assert "odak_uyari" in o and o["parca"] == 1


def test_parcalama():
    uzun = {"metin": "a" * (server.PARCA_BOYU * 2 + 5)}
    p = server._parcala(uzun, 3)
    assert p["toplam_parca"] == 3 and len(p["metin"]) == 5 and "devam" not in p
    assert "devam" in server._parcala(uzun, 1)
    assert server._parcala(uzun, 99)["parca"] == 3


def test_hiz_siniri_pencere(monkeypatch):
    monkeypatch.setattr(bedesten, "PENCERE_SN", 0.5)
    monkeypatch.setattr(bedesten, "PENCERE_ISTEK", 3)
    bedesten._zamanlar.clear()
    t = time.monotonic()
    for _ in range(4):
        bedesten._sira_bekle()
    assert time.monotonic() - t >= 0.5  # 4. istek pencerenin dolmasını bekledi
    bedesten._zamanlar.clear()


def test_tek_ifadeye_indir():
    assert bedesten._tek_ifadeye_indir('"imar para cezası" "savunma hakkı"') == '"imar para cezası" savunma hakkı'
    assert bedesten._tek_ifadeye_indir('"kira tespit" hakkaniyet') is None


GURULTULU = "\n".join(["KÜNYE", "MAHKEME", "SAYI", "TARAFLARIN İDDİA VE SAVUNMALARININ ÖZETİ"]
                      + [f"dolgu {i}" for i in range(30)]
                      + ["İşçinin performans düşüklüğü nedeniyle savunması alınmadan ve objektif kriter bildirilmeden fesih geçersizdir."]
                      + [f"dolgu2 {i}" for i in range(30)] + ["HÜKÜM"])


def test_odak_puanlama_genel_sozcugu_eler():
    o = server._odakla({"metin": GURULTULU}, "performans savunma kriter")
    assert "objektif kriter" in o["metin"]
    assert "SAVUNMALARININ ÖZETİ" not in o["metin"].split("[…]")[-2]  # başlık yalnız künye bölümünde
    assert o["terim_kapsami"] == "3/3" and o["eslesen_paragraf"] == 1


def test_odak_kismi_kapsam_uyarir():
    o = server._odakla({"metin": GURULTULU.replace("objektif kriter", "objektif ölçüt")}, "performans kriter zamanaşımı")
    assert "odak_uyari" in o


def test_mevzuat_kimligi():
    from acik_hukuk import mevzuat_ek
    assert mevzuat_ek.kimlik_mi("7.5.47398") == (7, 5, "47398")
    assert mevzuat_ek.kimlik_mi("TBK") is None
    assert server._kanun_disi("19.5.1") and not server._kanun_disi("1.5.6098") and not server._kanun_disi("6098")
    with pytest.raises(ValueError):
        mevzuat_ek.ara("x", tur="genelge-yok")
