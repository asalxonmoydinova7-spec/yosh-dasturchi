# Yoş dasturçi — saytni internetga oçiq HTTPS havola bilan işga tuşiriş (Cloudflare Tunnel, akkauntsiz).
# Havola (https://...trycloudflare.com) har işga tuşirilganda yangi bōladi.
# Tōxtatiş: şu oynani yoping yoki Ctrl+C bosing.

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$cloudflared = Join-Path $env:LOCALAPPDATA "cloudflared\cloudflared.exe"
$port = if ($env:PORT) { $env:PORT } else { "5000" }
$log = Join-Path $env:LOCALAPPDATA "cloudflared\tunnel.log"

if (-not (Test-Path $cloudflared)) {
    Write-Host "cloudflared topilmadi — yuklab olinmoqda (github.com/cloudflare/cloudflared)..." -ForegroundColor Yellow
    New-Item -ItemType Directory -Force (Split-Path $cloudflared) | Out-Null
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -UseBasicParsing "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe" -OutFile $cloudflared
    if ((Get-AuthenticodeSignature $cloudflared).SignerCertificate.Subject -notmatch "Cloudflare, Inc.") {
        Remove-Item $cloudflared -Force
        throw "Yuklangan fayl Cloudflare imzosiga ega emas — oçirildi."
    }
}

# 1) Flask server (agar işlamayotgan bōlsa)
$listening = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
if (-not $listening) {
    Write-Host "Sayt serveri işga tuşirilmoqda..." -ForegroundColor Cyan
    Start-Process -FilePath python -ArgumentList "app.py" -WorkingDirectory $root -WindowStyle Minimized
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Seconds 1
        if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) { break }
    }
}

# 2) Cloudflare Tunnel
Get-Process cloudflared -ErrorAction SilentlyContinue | Stop-Process -Force
Remove-Item $log, "$log.out" -ErrorAction SilentlyContinue
Write-Host "Cloudflare Tunnel oçilmoqda..." -ForegroundColor Cyan
$tunnel = Start-Process -FilePath $cloudflared -ArgumentList "tunnel --no-autoupdate --url http://127.0.0.1:$port" `
    -WindowStyle Hidden -RedirectStandardError $log -RedirectStandardOutput "$log.out" -PassThru
$url = $null
for ($i = 0; $i -lt 60 -and -not $url; $i++) {
    Start-Sleep -Seconds 1
    $match = Select-String -Path $log -Pattern "https://[a-z0-9-]+\.trycloudflare\.com" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($match) { $url = $match.Matches[0].Value }
}
if (-not $url) { throw "Tunnel havolasi olinmadi. Jurnal: $log" }

Set-Clipboard -Value $url
Write-Host ""
Write-Host "  Sayt internetda oçiq:  $url" -ForegroundColor Green
Write-Host "  (havola buferga nusxalandi — telefonga yuboring)"
Write-Host ""
Write-Host "Tōxtatiş uçun şu oynani yoping yoki Ctrl+C bosing."
try {
    Wait-Process -Id $tunnel.Id
} finally {
    Stop-Process -Id $tunnel.Id -Force -ErrorAction SilentlyContinue
}
