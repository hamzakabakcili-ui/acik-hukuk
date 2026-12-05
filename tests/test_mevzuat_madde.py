"""Madde numarası çözümü, madde ayıklama ve mülga tespiti (ağ gerektirmez)."""
import pytest

from turk_hukuku_mevzuat import mevzuat, registry

METIN = """Belirsiz alacak davası
MADDE 107– (Mülga:16/7/2026-7589/19 md.)

İnşaî dava
MADDE 108- (1) İnşaî dava yoluyla yeni bir hukuki durum yaratılması talep edilir.
Kısmi dava
MADDE 109- (1) Talep konusunun bir kısmı da dava yoluyla ileri sürülebilir.
(2) (Mülga: 1/4/2015-6644/4 md.)
Madde 109/a – (Ek: 1/1/2020-1111/1 md.) Ek düzenleme metni.
Madde 109/b – (Ek: 1/1/2020-1111/2 md.) İkinci ek düzenleme.
MADDE 110- (1) Davaların yığılması.
Ek Madde 1 – Ek madde metni.
Ek Madde 2 – İkinci ek madde.
GEÇİCİ MADDE 1- (1) Geçiş hükmü metni.
GEÇİCİ MADDE 2- (1) İkinci geçiş hükmü.
"""


@pytest.mark.parametrize("girdi,beklenen", [
    (344, ("", 344, "")), ("344", ("", 344, "")), ("5/A", ("", 5, "A")), ("5/a", ("", 5, "A")),
    ("18 / A", ("", 18, "A")), ("geçici 1", ("gecici", 1, "")), ("Geçici Madde 3", ("gecici", 3, "")),
    ("G.1", ("gecici", 1, "")), ("ek 2", ("ek", 2, "")), ("Ek Madde 2", ("ek", 2, "")),
    ("m. 41", ("", 41, "")),
])
def test_madde_numarasi(girdi, beklenen):
    assert mevzuat.madde_numarasi(girdi) == beklenen


def test_madde_numarasi_hatali():
    with pytest.raises(ValueError):
        mevzuat.madde_numarasi("yüz yedi")


def test_madde_etiketi():
    assert mevzuat.madde_etiketi("5/a") == "m.5/A"
    assert mevzuat.madde_etiketi("geçici 1") == "geçici m.1"
    assert mevzuat.madde_etiketi(107) == "m.107"


@pytest.mark.parametrize("no,bas,yok", [
    (108, "MADDE 108-", "MADDE 109"),
    (109, "MADDE 109-", "109/a"),
    ("109/a", "Madde 109/a", "109/b"),
    ("109/B", "Madde 109/b", "MADDE 110"),
    (110, "MADDE 110-", "Ek Madde 1"),
    ("ek 1", "Ek Madde 1", "Ek Madde 2"),
    ("geçici 1", "GEÇİCİ MADDE 1-", "GEÇİCİ MADDE 2"),
])
def test_madde_ayikla(no, bas, yok):
    m = mevzuat._madde_ayikla(METIN, no)
    assert m.startswith(bas) and yok not in m


def test_madde_ayikla_bulunamaz():
    assert mevzuat._madde_ayikla(METIN, "109/c") is None
    assert mevzuat._madde_ayikla(METIN, "ek 5") is None


def test_mulga_yalniz_madde_basinda():
    m107 = mevzuat._madde_ayikla(METIN, 107)
    assert mevzuat.mulga_bilgisi(m107) == {"mulga_tarihi": "16/7/2026", "kaldiran_kanun": "7589",
                                          "kaldiran_madde": 19}
    # yalnız bir fıkrası mülga olan madde mülga sayılmaz
    assert mevzuat.mulga_bilgisi(mevzuat._madde_ayikla(METIN, 109)) is None
    assert mevzuat.mulga_bilgisi(None) is None


def test_madde_mulga_uyarisi(monkeypatch):
    monkeypatch.setattr(mevzuat, "tam_metin", lambda k: {"kanun": "Hukuk Muhakemeleri Kanunu",
                        "mevzuat_id": "1.5.6100", "kaynak": "x", "metin": METIN})
    r = mevzuat.madde("HMK", 107)
    assert r["mulga"]["kaldiran_kanun"] == "7589"
    assert "geçiş hükmü" in r["uyari"] and "7589" in r["uyari"]
    r = mevzuat.madde("HMK", "109/a")
    assert r["mulga"] is None and r["uyari"] is None and "m.109/A" in r["atif"]


@pytest.mark.parametrize("girdi,kimlik", [
    ("İK", "1.5.4857"), ("ik", "1.5.4857"), ("İŞK", "1.5.4857"), ("7201", "1.3.7201"),
    ("Tebligat", "1.3.7201"), ("TK", "1.3.7201"), ("İcra", "1.3.2004"), ("1.3.7201", "1.3.7201"),
])
def test_kanun_takma_adlari(girdi, kimlik):
    assert registry.cozumle(girdi)[0] == kimlik
