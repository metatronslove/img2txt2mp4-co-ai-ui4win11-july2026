<#
.SYNOPSIS
    img2txt2mp4 uygulamasini baslatir (CUDA 13.1 ile, PyTorch cu121).
.DESCRIPTION
    - CUDA_PATH ve CUDA_HOME'u 13.1 olarak ayarlar.
    - PATH'ten diger CUDA surumlerini temizler, sadece 13.1'i kullanir.
    - Sanal ortamda torch kontrol eder, CUDA destekli degilse uyarir.
    - Diger bagimliliklari kurar (eksikse).
    - GPU kontrolu yapar.
    - main.py'yi calistirir.
.NOTES
    Yazar: metatronslove
    Tarih: 2026-06-30
#>

Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process -Force

Write-Host "`n=== CUDA Ortam Degiskenleri Kontrolu ===" -ForegroundColor Cyan

# CUDA_VISIBLE_DEVICES
if (Test-Path env:CUDA_VISIBLE_DEVICES) {
    Write-Host "CUDA_VISIBLE_DEVICES zaten tanimli: $env:CUDA_VISIBLE_DEVICES (degistirilmedi)" -ForegroundColor Green
} else {
    $env:CUDA_VISIBLE_DEVICES = "0,1"
    Write-Host "CUDA_VISIBLE_DEVICES = 0,1 olarak ayarlandi." -ForegroundColor Yellow
}

# CUDA_PATH ve CUDA_HOME'u 11.8 olarak sabitle
$env:CUDA_PATH = "C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v13.1"
$env:CUDA_HOME = $env:CUDA_PATH
Write-Host "CUDA_PATH = $env:CUDA_PATH olarak ayarlandi (gecici)." -ForegroundColor Cyan

# PATH'i duzenle: Sadece 11.8'in bin dizinini ekle
$cudaBin = Join-Path $env:CUDA_PATH "bin"
$newPath = @()
foreach ($p in $env:Path -split ';') {
    if ($p -notmatch 'CUDA') {
        $newPath += $p
    }
}
$env:Path = "$cudaBin;" + ($newPath -join ';')
Write-Host "PATH guncellendi: Sadece $cudaBin kullaniliyor." -ForegroundColor Cyan

# PYTORCH_CUDA_ALLOC_CONF
if (Test-Path env:PYTORCH_CUDA_ALLOC_CONF) {
    Write-Host "PYTORCH_CUDA_ALLOC_CONF zaten tanimli: $env:PYTORCH_CUDA_ALLOC_CONF (degistirilmedi)" -ForegroundColor Green
} else {
    $env:PYTORCH_CUDA_ALLOC_CONF = "max_split_size_mb:512"
    Write-Host "PYTORCH_CUDA_ALLOC_CONF = max_split_size_mb:512 olarak ayarlandi." -ForegroundColor Yellow
}

# CUDA_LAUNCH_BLOCKING
if (Test-Path env:CUDA_LAUNCH_BLOCKING) {
    Write-Host "CUDA_LAUNCH_BLOCKING zaten tanimli: $env:CUDA_LAUNCH_BLOCKING (degistirilmedi)" -ForegroundColor Green
} else {
    $env:CUDA_LAUNCH_BLOCKING = "0"
    Write-Host "CUDA_LAUNCH_BLOCKING = 0 olarak ayarlandi." -ForegroundColor Yellow
}

# Sistem CUDA surumu (nvidia-smi'den)
$cudaVersion = (nvidia-smi --query-gpu=driver_version --format=csv,noheader -i 0) -replace '\.', '.'
Write-Host "Sistem CUDA driver surumu: $cudaVersion" -ForegroundColor Cyan
Write-Host "Kullanilacak CUDA Toolkit: v13.1 (PyTorch cu121)" -ForegroundColor Yellow

# Sanal ortam kontrolu
if (-not (Test-Path ".\venv")) {
    Write-Host "`nSanal ortam olusturuluyor..." -ForegroundColor Cyan
    python -m venv venv
} else {
    Write-Host "`nSanal ortam zaten mevcut, kullaniliyor." -ForegroundColor Green
}

Write-Host "`nSanal ortam aktiflestiriliyor..." -ForegroundColor Cyan
.\venv\Scripts\Activate.ps1

# Sanal ortamda torch kontrol et
Write-Host "`n=== Sanal Ortam Torch Kontrolu ===" -ForegroundColor Cyan
$torchVersion = python -c "import torch; print(torch.__version__)" 2>$null
$torchCuda = python -c "import torch; print(torch.cuda.is_available())" 2>$null
Write-Host "Mevcut torch surumu: $torchVersion, CUDA: $torchCuda"

if ($torchCuda -eq "True") {
    Write-Host "✅ Sanal ortamda CUDA torch mevcut ve calisiyor." -ForegroundColor Green
} else {
    Write-Host "`n⚠️ Sanal ortamda CUDA torch bulunamadi veya calismiyor." -ForegroundColor Yellow
    Write-Host "Mevcut torch surumu: $torchVersion" -ForegroundColor Cyan
    Write-Host "Eger torch CPU surumu ise (ornegin 2.12.1+cpu), CUDA surumu kurmaniz gerekir." -ForegroundColor Yellow
    Write-Host "Bunun icin su komutlari manuel calistirin:" -ForegroundColor Cyan
    Write-Host "  pip uninstall torch torchvision torchaudio" -ForegroundColor White
    Write-Host "  pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121" -ForegroundColor White
    Write-Host "`nVeya script'i otomatik yapilandirmak icin 'y' yazin:" -ForegroundColor Yellow
    $response = Read-Host "Otomatik kurulum yapilsin mi? (y/n)"
    if ($response -eq "y") {
        Write-Host "Mevcut torch kaldiriliyor ve CUDA 13.1 (cu121) surumu kuruluyor..." -ForegroundColor Cyan
        pip uninstall -y torch torchvision torchaudio 2>$null
        pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121 --force-reinstall --no-cache-dir
        $torchCuda2 = python -c "import torch; print(torch.cuda.is_available())" 2>$null
        if ($torchCuda2 -eq "True") {
            Write-Host "✅ CUDA torch kurulumu basarili." -ForegroundColor Green
        } else {
            Write-Host "❌ CUDA torch kurulumu basarisiz!" -ForegroundColor Red
            Write-Host "Lutfen CUDA 13.1 Toolkit'in dogru kuruldugunu kontrol edin." -ForegroundColor Yellow
            Read-Host "Cikmak icin Enter..."
            exit 1
        }
    } else {
        Write-Host "Manuel kurulum yapilacak. Script sonlandiriliyor." -ForegroundColor Yellow
        Read-Host "Cikmak icin Enter..."
        exit 1
    }
}

# Diger bagimliliklar
Write-Host "`n=== Diger Bagimliliklar Kontrol Ediliyor ===" -ForegroundColor Cyan
pip install -r requirements.txt

# GPU testi (detayli)
Write-Host "`n=== GPU Kontrolu ===" -ForegroundColor Cyan
$testScript = @"
import torch
import sys
print(f"PyTorch surumu: {torch.__version__}")
print(f"CUDA kullanilabilir mi? {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"CUDA surumu: {torch.version.cuda}")
    print(f"GPU sayisi: {torch.cuda.device_count()}")
    for i in range(torch.cuda.device_count()):
        print(f"GPU {i}: {torch.cuda.get_device_name(i)}")
else:
    print("CUDA kullanilamiyor.")
    sys.exit(1)
"@
python -c $testScript
if ($LASTEXITCODE -ne 0) {
    Write-Host "`n❌ GPU testi basarisiz! Uygulama calistirilamaz." -ForegroundColor Red
    Write-Host "Lutfen CUDA_PATH'in dogru oldugundan emin olun: $env:CUDA_PATH" -ForegroundColor Cyan
    Read-Host "Cikmak icin Enter..."
    exit 1
}

# Uygulamayi baslat
Write-Host "`n=== Uygulama Baslatiliyor ===" -ForegroundColor Cyan
python main.py

Read-Host "`nCikmak icin Enter..."
