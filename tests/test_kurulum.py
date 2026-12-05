"""Kurulum testleri: gerçek ev dizinine dokunmaz (HOME/CODEX_HOME geçici dizine yönlendirilir)."""
import tomllib
from pathlib import Path

import pytest

from acik_hukuk import kurulum


@pytest.fixture
def ev(tmp_path, monkeypatch):
    monkeypatch.setattr(kurulum.Path, "home", lambda: tmp_path)
    monkeypatch.delenv("CODEX_HOME", raising=False)
    return tmp_path


def test_windows_yolu_gecerli_toml(monkeypatch):
    monkeypatch.setattr(kurulum, "_komut_yolu", lambda: r"C:\Users\Av. Ayşe\.local\bin\acik-hukuk.exe")
    veri = tomllib.loads(kurulum.mcp_blogu())
    s = veri["mcp_servers"]["acik-hukuk"]
    assert s["command"] == r"C:\Users\Av. Ayşe\.local\bin\acik-hukuk.exe"
    assert s["args"] == ["sunucu"]


def test_kur_mevcut_ayari_korur_ve_tekrarlanabilir(ev):
    cfg = ev / ".codex" / "config.toml"
    cfg.parent.mkdir()
    cfg.write_text('model = "gpt-5"\n\n[mcp_servers.baska]\ncommand = "x"\n', encoding="utf-8")
    kurulum.config_yaz()
    kurulum.config_yaz()  # ikinci kez: blok çoğalmamalı
    metin = cfg.read_text(encoding="utf-8")
    assert metin.count("[mcp_servers.acik-hukuk]") == 1
    veri = tomllib.loads(metin)
    assert veri["model"] == "gpt-5" and "baska" in veri["mcp_servers"]
    assert list(cfg.parent.glob("config.toml.yedek-*"))
    kurulum.config_temizle()
    veri = tomllib.loads(cfg.read_text(encoding="utf-8"))
    assert "acik-hukuk" not in veri["mcp_servers"] and veri["model"] == "gpt-5"


def test_skiller_kopyalanir_ve_silinir(ev):
    (ev / ".claude").mkdir()
    yazilan = kurulum.skilleri_kopyala()
    assert (ev / ".agents/skills/hukuki-arastirma/SKILL.md").is_file()
    assert (ev / ".claude/skills/dilekce-taslak/SKILL.md").is_file()
    assert (ev / ".claude/skills/dilekce-taslak/references/turler/istinaf.md").is_file()
    assert (ev / ".agents/skills/dilekce-taslak/references/bolumler.md").is_file()
    assert len(yazilan) == 2 * len(kurulum.skill_adlari())
    kurulum.skilleri_sil()
    assert not (ev / ".agents/skills/hukuki-arastirma").exists()


def test_skill_on_bilgisi():
    for ad in kurulum.skill_adlari():
        metin = (Path(kurulum.__file__).parent / "skills" / ad / "SKILL.md").read_text(encoding="utf-8")
        assert metin.startswith("---\nname: " + ad + "\ndescription: ")
