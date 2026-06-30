<#
.SYNOPSIS
    Uygulamayi baslatir, CUDA ortam degiskenlerini kontrol eder.
.DESCRIPTION
    - CUDA_VISIBLE_DEVICES, CUDA_PATH, PYTORCH_CUDA_ALLOC_CONF, CUDA_LAUNCH_BLOCKING kontrol edilir.
    - Mevcut degiskenler degistirilmez.
    - Venv'e CUDA destekli torch kurulur (sistem torch'u degismez).
    - main.py calistirilir.
.NOTES
    Yazar: Sistem Entegrasyon
    Tarih: 2026-06-30
#>

Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process -Force

Write-Host "`n=== CUDA Ortam Degiskenleri Kontrolu ===" -ForegroundColor Cyan

# CUDA_VISIBLE_DEVICES kontrol
if (Test-Path env:CUDA_VISIBLE_DEVICES) {
    Write-Host "CUDA_VISIBLE_DEVICES zaten tanimli: $env:CUDA_VISIBLE_DEVICES (degistirilmedi)" -ForegroundColor Green
} else {
    $env:CUDA_VISIBLE_DEVICES = "0,1"
    Write-Host "CUDA_VISIBLE_DEVICES = 0,1 olarak ayarlandi." -ForegroundColor Yellow
}

# CUDA_PATH kontrol
$cudaPath = $env:CUDA_PATH
if ($cudaPath) {
    Write-Host "CUDA_PATH zaten tanimli: $cudaPath (degistirilmedi)" -ForegroundColor Green
} else {
    $defaultCuda = "C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.4"
    if (Test-Path $defaultCuda) {
        $env:CUDA_PATH = $defaultCuda
        $env:CUDA_HOME = $defaultCuda
        Write-Host "CUDA_PATH otomatik bulundu: $defaultCuda" -ForegroundColor Yellow
    } else {
        Write-Host "UYARI: CUDA_PATH bulunamadi! Lütfen CUDA Toolkit'i kontrol edin." -ForegroundColor Red
    }
}

# PYTORCH_CUDA_ALLOC_CONF kontrol
if (Test-Path env:PYTORCH_CUDA_ALLOC_CONF) {
    Write-Host "PYTORCH_CUDA_ALLOC_CONF zaten tanimli: $env:PYTORCH_CUDA_ALLOC_CONF (degistirilmedi)" -ForegroundColor Green
} else {
    $env:PYTORCH_CUDA_ALLOC_CONF = "max_split_size_mb:512"
    Write-Host "PYTORCH_CUDA_ALLOC_CONF = max_split_size_mb:512 olarak ayarlandi." -ForegroundColor Yellow
}

# CUDA_LAUNCH_BLOCKING kontrol
if (Test-Path env:CUDA_LAUNCH_BLOCKING) {
    Write-Host "CUDA_LAUNCH_BLOCKING zaten tanimli: $env:CUDA_LAUNCH_BLOCKING (degistirilmedi)" -ForegroundColor Green
} else {
    $env:CUDA_LAUNCH_BLOCKING = "0"
    Write-Host "CUDA_LAUNCH_BLOCKING = 0 olarak ayarlandi." -ForegroundColor Yellow
}

# Sanal ortam kontrol ve aktiflestirme
if (-not (Test-Path ".\venv")) {
    Write-Host "`nSanal ortam olusturuluyor..." -ForegroundColor Cyan
    python -m venv venv
}

Write-Host "`nSanal ortam aktiflestiriliyor..." -ForegroundColor Cyan
.\venv\Scripts\Activate.ps1

# CUDA destekli torch'u sanal ortama kur (sistem torch'u degismez)
Write-Host "`n=== Sanal Ortama CUDA Torch Kurulumu ===" -ForegroundColor Cyan
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# Diger bagimliliklar
Write-Host "`n=== Diger Bagimliliklar Kuruluyor ===" -ForegroundColor Cyan
pip install -r requirements.txt

# PyTorch CUDA kontrolu (sanal ortam uzerinden)
Write-Host "`n=== Sanal Ortam PyTorch CUDA Kontrolu ===" -ForegroundColor Cyan
python -c "import torch; print('PyTorch surumu:', torch.__version__); print('CUDA kullanilabilir mi?', torch.cuda.is_available()); print('GPU sayisi:', torch.cuda.device_count() if torch.cuda.is_available() else 0); print('GPU 0:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'Yok')" 2>$null

# Uygulamayi baslat
Write-Host "`n=== Uygulama Baslatiliyor ===" -ForegroundColor Cyan
python main.py

Read-Host "`nCikmak icin Enter..."
