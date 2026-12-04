# acik-hukuk kurulumu (Windows). PowerShell'e tek satir:
#   irm https://raw.githubusercontent.com/hamzakabakcili-ui/acik-hukuk/main/kurulum/windows.ps1 | iex
# Zip'ten: klasordeki 'Windows-Kur.bat' dosyasina cift tiklayin.
#
# Not: Bu dosya bilerek yalnizca ASCII karakter icerir. Windows PowerShell 5.1, BOM'suz
# dosyalari ANSI okur; BOM ise 'irm | iex' ile calistirmada risklidir. Turkce iletiler
# Python tarafinda (acik-hukuk kur) basilir.
$ErrorActionPreference = "Stop"
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}
$env:PYTHONIOENCODING = "utf-8"

# 'irm | iex' ile calisirken 'exit' kullanicinin PowerShell penceresini kapatir; bu yuzden
# hata durumunda yalnizca CI'da cikis kodu veriyoruz, aksi halde betikten donuyoruz.
function Dur([string]$Mesaj) {
    Write-Host "HATA: $Mesaj" -ForegroundColor Red
    if ($env:CI) { exit 1 }
    throw $Mesaj
}

# Kaynak: 1) ACIK_HUKUK_KAYNAK  2) betigin bulundugu acilmis zip klasoru  3) GitHub (git gerekmez)
if ($env:ACIK_HUKUK_KAYNAK) {
    $Kaynak = $env:ACIK_HUKUK_KAYNAK
} elseif ($PSScriptRoot -and (Test-Path (Join-Path $PSScriptRoot "..\pyproject.toml"))) {
    $Kaynak = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
} else {
    $Kaynak = "https://github.com/hamzakabakcili-ui/acik-hukuk/archive/refs/heads/main.zip"
}

Write-Host "== acik-hukuk kurulumu =="
$env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "-> uv (Python arac yoneticisi) kuruluyor..."
    powershell -ExecutionPolicy ByPass -NoProfile -Command "irm https://astral.sh/uv/install.ps1 | iex"
    $env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
}

Write-Host "-> acik-hukuk kuruluyor/guncelleniyor ($Kaynak)..."
$ErrorActionPreference = "Continue"   # uv ilerleme bilgisini stderr'e yazar; hata sayilmasin
uv tool install --force --reinstall --python 3.12 $Kaynak
if ($LASTEXITCODE -ne 0) { Dur "acik-hukuk kurulamadi." }

$Bin = (uv tool dir --bin).Trim()
Write-Host "-> Codex ayarlaniyor..."
& "$Bin\acik-hukuk.exe" kur
if ($LASTEXITCODE -ne 0) { Dur "Codex ayari yazilamadi." }
Write-Host ""
& "$Bin\acik-hukuk.exe" dene
if ($LASTEXITCODE -ne 0) { Write-Host "(Erisim denemesi basarisiz; internet baglantinizi kontrol edin.)" }
