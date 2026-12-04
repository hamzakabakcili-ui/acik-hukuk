# acik-hukuk kurulumu (Windows). PowerShell'e tek satır:
#   Tek satır:  irm https://raw.githubusercontent.com/hamzakabakcili-ui/acik-hukuk/main/kurulum/windows.ps1 | iex
#   Zip'ten:    klasördeki 'Windows-Kur.bat' dosyasına çift tıklayın
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
# Kaynak: 1) ACIK_HUKUK_KAYNAK  2) betiğin bulunduğu açılmış zip klasörü  3) GitHub (git gerekmez)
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
    Write-Host "-> uv (Python araç yöneticisi) kuruluyor..."
    powershell -ExecutionPolicy ByPass -NoProfile -Command "irm https://astral.sh/uv/install.ps1 | iex"
    $env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
}

Write-Host "-> acik-hukuk kuruluyor/güncelleniyor ($Kaynak)..."
uv tool install --force --reinstall --python 3.12 $Kaynak
if ($LASTEXITCODE -ne 0) { throw "acik-hukuk kurulamadı." }

$Bin = (uv tool dir --bin).Trim()
Write-Host "-> Codex ayarlanıyor..."
& "$Bin\acik-hukuk.exe" kur
Write-Host ""
& "$Bin\acik-hukuk.exe" dene
if ($LASTEXITCODE -ne 0) { Write-Host "(Erişim denemesi başarısız; internet bağlantınızı kontrol edin.)" }
