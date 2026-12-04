"""Codex (masaüstü uygulaması, CLI, IDE) için kurulum — Mac, Windows ve Linux'ta aynı kod.

Yaptıkları:
  1. ~/.codex/config.toml'a [mcp_servers.acik-hukuk] bloğunu yazar (yedek alarak).
  2. Skill'leri ~/.agents/skills/ altına kopyalar (Codex uygulaması buradan okur).
  3. ~/.claude varsa skill'leri ~/.claude/skills/ altına da kopyalar (Claude Code için).
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
import tomllib
from importlib.resources import as_file, files
from pathlib import Path

AD = "acik-hukuk"
BAS = "# >>> acik-hukuk (otomatik; elle düzenlemeyin) >>>"
SON = "# <<< acik-hukuk <<<"


def _ev() -> Path:
    return Path.home()


def codex_dizini() -> Path:
    return Path(os.environ.get("CODEX_HOME") or _ev() / ".codex")


def _komut_yolu() -> str:
    """MCP sunucusunu başlatacak programın MUTLAK yolu.

    Masaüstü uygulamaları terminalin PATH'ini görmeyebilir; bu yüzden mutlak yol yazıyoruz.
    `uv tool install` ile kurulduysa çalışan betiğin yanındaki acik-hukuk(.exe) kullanılır.
    """
    exe = "acik-hukuk.exe" if os.name == "nt" else "acik-hukuk"
    adaylar = [Path(sys.argv[0]).resolve().with_name(exe), Path(sys.argv[0]).resolve()]
    bulunan = shutil.which("acik-hukuk")
    if bulunan:
        adaylar.append(Path(bulunan))
    for a in adaylar:
        if a.is_file() and a.name.lower().startswith("acik-hukuk"):
            return str(a)
    # son çare: bu Python ile modül olarak çalıştır
    return sys.executable


def mcp_blogu() -> str:
    komut = _komut_yolu()
    ad = komut.replace("\\", "/").rsplit("/", 1)[-1].lower()
    args = ["sunucu"] if ad.startswith("acik-hukuk") else ["-m", "acik_hukuk", "sunucu"]
    # json.dumps, TOML'un çift tırnaklı dizesiyle uyumludur ve Windows'taki ters
    # eğik çizgileri (C:\Users\...) doğru kaçırır; hatalı kaçış Codex uygulamasını kilitler.
    return "\n".join([
        BAS,
        f"[mcp_servers.{AD}]",
        f"command = {json.dumps(komut)}",
        f"args = {json.dumps(args)}",
        "startup_timeout_sec = 30",
        "tool_timeout_sec = 120",
        SON,
        "",
    ])


def _bloku_cikar(metin: str) -> str:
    if BAS in metin and SON in metin:
        once, _, kalan = metin.partition(BAS)
        _, _, sonra = kalan.partition(SON)
        metin = once.rstrip("\n") + "\n" + sonra.lstrip("\n")
    return metin.strip("\n") + ("\n" if metin.strip() else "")


def config_yaz() -> Path:
    yol = codex_dizini() / "config.toml"
    yol.parent.mkdir(parents=True, exist_ok=True)
    eski = yol.read_text(encoding="utf-8") if yol.exists() else ""
    if f"[mcp_servers.{AD}]" in eski and BAS not in eski:
        raise SystemExit(f"{yol} içinde elle eklenmiş [mcp_servers.{AD}] var; silip tekrar deneyin.")
    yeni = _bloku_cikar(eski)
    yeni = (yeni + "\n" if yeni else "") + mcp_blogu()
    tomllib.loads(yeni)  # geçersiz TOML yazmayalım
    if eski:
        shutil.copy2(yol, yol.with_name(f"config.toml.yedek-{time.strftime('%Y%m%d-%H%M%S')}"))
    yol.write_text(yeni, encoding="utf-8")
    return yol


def config_temizle() -> Path | None:
    yol = codex_dizini() / "config.toml"
    if not yol.exists():
        return None
    eski = yol.read_text(encoding="utf-8")
    if BAS not in eski:
        return None
    shutil.copy2(yol, yol.with_name(f"config.toml.yedek-{time.strftime('%Y%m%d-%H%M%S')}"))
    yol.write_text(_bloku_cikar(eski), encoding="utf-8")
    return yol


def skill_hedefleri() -> list[Path]:
    hedefler = [_ev() / ".agents" / "skills"]
    if (_ev() / ".claude").is_dir():
        hedefler.append(_ev() / ".claude" / "skills")
    return hedefler


def skill_adlari() -> list[str]:
    kok = files("acik_hukuk") / "skills"
    return sorted(p.name for p in kok.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())


def skilleri_kopyala() -> list[Path]:
    yazilan = []
    with as_file(files("acik_hukuk") / "skills") as kaynak:
        for hedef_kok in skill_hedefleri():
            hedef_kok.mkdir(parents=True, exist_ok=True)
            for ad in skill_adlari():
                hedef = hedef_kok / ad
                if hedef.is_symlink() or hedef.is_file():
                    hedef.unlink()
                elif hedef.exists():
                    shutil.rmtree(hedef)
                # sembolik bağ değil gerçek kopya: Codex bağları bazen görmüyor
                shutil.copytree(Path(kaynak) / ad, hedef)
                yazilan.append(hedef)
    return yazilan


def skilleri_sil() -> list[Path]:
    silinen = []
    for hedef_kok in skill_hedefleri():
        for ad in skill_adlari():
            hedef = hedef_kok / ad
            if hedef.exists():
                shutil.rmtree(hedef)
                silinen.append(hedef)
    return silinen


def kur() -> None:
    yol = config_yaz()
    print(f"✓ Codex ayarı yazıldı: {yol}")
    for s in skilleri_kopyala():
        print(f"✓ Skill kopyalandı: {s}")
    print("\nBitti. Codex uygulamasını TAMAMEN kapatıp yeniden açın.")
    print("Deneme: Codex'e 'Kira tespit davasında hakkaniyet indirimi hakkında Yargıtay kararı bul' yazın.")


def kaldir() -> None:
    yol = config_temizle()
    print(f"✓ Codex ayarından çıkarıldı: {yol}" if yol else "Codex ayarında acik-hukuk bulunamadı.")
    for s in skilleri_sil():
        print(f"✓ Skill silindi: {s}")
    print("Programın kendisini silmek için: uv tool uninstall acik-hukuk")


def durum() -> int:
    """Kurulumu denetler: config.toml geçerli mi, komut yolu var mı, skill'ler yerinde mi."""
    hata = 0
    yol = codex_dizini() / "config.toml"
    if not yol.exists():
        print(f"✗ {yol} yok — 'acik-hukuk kur' çalıştırın.")
        return 1
    try:
        veri = tomllib.loads(yol.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as e:
        print(f"✗ {yol} geçersiz TOML ({e}). Codex açılmayabilir; yedekten geri yükleyin.")
        return 1
    s = (veri.get("mcp_servers") or {}).get(AD)
    if not s:
        print(f"✗ {yol} içinde [mcp_servers.{AD}] yok — 'acik-hukuk kur' çalıştırın.")
        return 1
    komut = Path(s.get("command", ""))
    print(f"{'✓' if komut.exists() else '✗'} MCP komutu: {komut}")
    hata |= not komut.exists()
    for kok in skill_hedefleri():
        for ad in skill_adlari():
            var = (kok / ad / "SKILL.md").is_file()
            print(f"{'✓' if var else '✗'} Skill: {kok / ad}")
            hata |= (not var and kok == skill_hedefleri()[0])
    return int(hata)
