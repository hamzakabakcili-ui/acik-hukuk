# acik-hukuk kurulumu (Windows). PowerShell'e tek satır:
#   irm https://raw.githubusercontent.com/hamzakabakcili-ui/acik-hukuk/main/kurulum/windows.ps1 | iex
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$Kaynak = if ($env:ACIK_HUKUK_KAYNAK) { $env:ACIK_HUKUK_KAYNAK } else { "git+https://github.com/hamzakabakcili-ui/acik-hukuk" }

Write-Host "== acik-hukuk kurulumu =="
$env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "-> uv (Python araç yöneticisi) kuruluyor..."
    powershell -ExecutionPolicy ByPass -NoProfile -Command "irm https://astral.sh/uv/install.ps1 | iex"
    $env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
}

Write-Host "-> acik-hukuk indiriliyor/güncelleniyor..."
uv tool install --force --python 3.12 $Kaynak
if ($LASTEXITCODE -ne 0) { throw "acik-hukuk kurulamadı." }

$Bin = (uv tool dir --bin).Trim()
Write-Host "-> Codex ayarlanıyor..."
& "$Bin\acik-hukuk.exe" kur
Write-Host ""
& "$Bin\acik-hukuk.exe" dene
if ($LASTEXITCODE -ne 0) { Write-Host "(Erişim denemesi başarısız; internet bağlantınızı kontrol edin.)" }
