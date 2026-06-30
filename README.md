# 🎬 img2txt2mp4-co-ai-ui4win11-july2026

**Text-to-Video + Image-to-Text Çift GPU Üretim Sistemi | Windows 11 | TUI Arayüzü**

> Geliştirici: [@metatronslove](https://github.com/metatronslove)  
> Sürüm: 1.0.0 (Temmuz 2026)

---

## 🧠 Sistem Özeti

Bu proje, **iki adet NVIDIA GPU** (8 GB VRAM veya üzeri) kullanarak:

1. **Görsel betimleme** (Image-to-Text) yapar,
2. **Alt-promptlar** oluşturur (Ollama ile),
3. **Video segmentleri** üretir (Text-to-Video modeli ile),
4. **Latent aktarımı** ile görsel süreklilik sağlar,
5. Tüm segmentleri **otomatik birleştirir**,
6. Tüm süreci **terminal tabanlı kullanıcı arayüzü (TUI)** üzerinden yönetir.

---

## ⚙️ Minimum Donanım Gereksinimleri

| Bileşen | Minimum Değer | Önerilen |
|---------|---------------|----------|
| **GPU** | 2 x 8 GB VRAM (NVIDIA, CUDA 12.x desteği) | 2 x 16 GB VRAM |
| **RAM** | 32 GB (64 GB Pagefile ile) | 64 GB fiziksel RAM |
| **SSD Boş Alan** | 128 GB | 256 GB |
| **İşletim Sistemi** | Windows 11 Pro (sürüm 23H2+) | Windows 11 Pro |
| **CUDA Toolkit** | 12.1 veya 12.4 | 12.4 |
| **FFmpeg** | 6.0+ (PATH'de) | 7.0+ |

> 📌 *Pagefile ayarı: Sistem → Gelişmiş → Performans → Sanal Bellek → Özel boyut: 64 GB (başlangıç ve maksimum).*

---

## 🛠️ Sıfır Kurulum (Fresh Install) – Yeni Windows'a Kurulum

Bu bölüm, **hiçbir yazılımın yüklü olmadığı** varsayılan bir Windows 11 sisteminde projeyi çalıştırmak için gereken tüm adımları içerir.

### 1. Chocolatey (Windows Paket Yöneticisi) Kurulumu
Chocolatey, tüm bağımlılıkları tek komutla kurmamızı sağlar.

```powershell
# PowerShell'i Yönetici olarak açın ve çalıştırın:
Set-ExecutionPolicy Bypass -Scope Process -Force
[System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
```

### 2. Temel Bağımlılıkları Chocolatey ile Kur
```powershell
choco install git ffmpeg python ollama -y
choco install cuda --version=12.4.0 -y   # CUDA Toolkit
```

> **Not:** CUDA kurulumu yeniden başlatma gerektirebilir. İşlem sonrası bilgisayarı bir kez yeniden başlatın.

### 3. NVIDIA Sürücüleri (En Son Studio Sürücüsü)
```powershell
# NVIDIA sürücüsü indirme sayfası (manuel): https://www.nvidia.com/Download/index.aspx
# Veya Chocolatey ile (deneysel):
choco install nvidia-display-driver -y
```

### 4. Ortam Değişkenlerini Kontrol Et
```powershell
# CUDA_PATH otomatik olarak C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.4
# FFmpeg PATH'e eklenir (choco ile otomatik)
# Python PATH'e eklenir (choco ile otomatik)
```

### 5. Ollama Sunucusunu Başlat
```powershell
ollama serve
# (Yeni bir PowerShell penceresinde)
ollama pull llama3   # Veya istediğiniz modeli çekin
```

### 6. Proje Klasörünü Oluştur ve Klonla
```powershell
mkdir C:\Projects
cd C:\Projects
git clone https://github.com/metatronslove/img2txt2mp4-co-ai-ui4win11-july2026.git
cd img2txt2mp4-co-ai-ui4win11-july2026
```

### 7. Sanal Ortam ve Bağımlılıklar
```powershell
python -m venv venv
.\venv\Scripts\Activate
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
pip install -r requirements.txt
```

> `requirements.txt` zaten proje içinde mevcuttur.

### 8. Model İndirme
İlk çalıştırmada `main.py` eksik modelleri otomatik indirir. Alternatif olarak manuel:
```powershell
python download.py
```

### 9. Çalıştır
```powershell
.\run.ps1
```

---

## 🚀 Hızlı Başlangıç (Zaten hazır sistemde)

```powershell
git clone https://github.com/metatronslove/img2txt2mp4-co-ai-ui4win11-july2026.git
cd img2txt2mp4-co-ai-ui4win11-july2026
.\venv\Scripts\Activate
.\run.ps1
```

---

## 📁 Proje Yapısı

```
img2txt2mp4-co-ai-ui4win11-july2026/
├── config.py                 # Tüm ayarlar (model yolları, GPU, oranlar)
├── download.py               # Eksik modelleri indirir (sadece eksikleri)
├── image_captioner.py        # BLIP-base ile görsel betimleme (GPU 1)
├── video_generator.py        # Text-to-Video modeli (GPU 0)
├── ollama_client.py          # Ollama ile alt-prompt üretimi
├── utils.py                  # Video kaydet, birleştir, hex isimlendirme
├── orchestrator.py           # Ana iş akışı (segment üretimi + birleştirme)
├── tui_app.py                # Terminal UI (urwid)
├── main.py                   # Model kontrolü, indirme, TUI başlatma
├── run.ps1                   # Windows PowerShell başlatıcı (CUDA kontrollü)
├── requirements.txt          # Python bağımlılıkları
├── README.md                 # Bu dosya
└── segments/                 # Geçici segment dosyaları (otomatik oluşur)
└── output/                   # Final video (otomatik oluşur)
└── models/                   # İndirilen modeller (otomatik oluşur)
```

---

## 🧩 Kullanılan Modeller

| Model | Amaç | Boyut | Çalıştığı GPU |
|-------|------|-------|---------------|
| `ali-vilab/text-to-video-ms-1.7b` | Metinden video üretimi | ~3 GB | GPU 0 |
| `Salesforce/blip-image-captioning-base` | Görsel betimleme | ~1 GB | GPU 1 |
| *Ollama (kullanıcı seçimi)* | Alt‑prompt üretimi | değişken | CPU (Ollama sunucusu) |

---

## 🖥️ TUI Kullanım Kılavuzu

| Alan | Açıklama |
|------|----------|
| **Pozitif Prompt** | Ana senaryo metni (zorunlu) |
| **Negatif Prompt** | İstenmeyen öğeler (opsiyonel) |
| **Başlangıç Görseli** | Sahne betimlemesi için (otomatik betimlenir) |
| **Karakter Görselleri** | Karakter betimlemesi için (otomatik betimlenir) |
| **Çözünürlük** | 240p veya 480p |
| **Aspect Oranı** | 9:16 (dikey) veya 16:9 (yatay) |
| **Kare Sayısı** | Segment başına kare sayısı (varsayılan: 300) |
| **FPS** | Saniyedeki kare sayısı (varsayılan: 24) |
| **▶ Başlat** | Üretim sürecini başlatır |
| **Log** | Kaydırılabilir işlem günlüğü |
| **Durum** | Mevcut aşama ve ilerleme çubuğu |

> Fare ile dosya seçimi için **📂 Seç** butonları kullanılır.

---

## 🔄 İş Akışı Detayları

```mermaid
graph TD
    A[Kullanıcı TUI'den Prompt ve Görselleri Girer] --> B[ImageCaptioner: GPU 1'de görselleri betimler]
    B --> C[Ollama: Ana prompt'u alt-promptlara böler]
    C --> D[VideoGenerator: GPU 0'da her alt-prompt'u segment olarak üretir]
    D --> E[Latent aktarımı ile sonraki segment görsel süreklilik kazanır]
    E --> F[Segmentler kaydedilir: segment_0000.mp4, segment_0001.mp4...]
    F --> G[FFmpeg ile tüm segmentler birleştirilir]
    G --> H[Final video output/final_video.mp4 olarak kaydedilir]
    H --> I[TUI'de tamamlandı mesajı]
```

**Detaylı açıklama:**

1. **Görsel Betimleme (GPU 1)**
   - `ImageCaptioner` sınıfı, verilen başlangıç ve karakter görsellerini yükler.
   - `BLIP` modeli ile görseli metin açıklamasına dönüştürür (ortalama 1 saniye/görsel).
   - Bu metin, ana prompt'un önüne eklenir.

2. **Ollama ile Alt-Prompt Üretimi**
   - `ollama_client.py`, çalışan Ollama sunucusundaki aktif modeli otomatik bulur.
   - Ana prompt'u, her biri yaklaşık `num_frames / fps` saniyelik alt-promptlara böler.
   - Yanıt JSON formatında (`["scene1", "scene2", ...]`) döner.

3. **Segment Üretimi (GPU 0)**
   - Her alt-prompt, `VideoGenerator` ile `TextToVideoSDPipeline` kullanılarak video segmentine dönüştürülür.
   - İlk segmentin **latent çıktısı**, bir sonraki segmente aktarılarak görsel süreklilik sağlanır.
   - Segment isimleri hexadecimal artan sırada verilir (`segment_0000.mp4`).
   - Her segmentten sonra `torch.cuda.empty_cache()` ile bellek temizlenir.

4. **Birleştirme**
   - Tüm segmentler sırasıyla `ffmpeg -f concat` ile birleştirilir.
   - Final video `output/final_video.mp4` olarak kaydedilir.

---

## ⚡ Performans Notları

- **300 frame / 24 FPS** = 12.5 saniye/segment.
- **Önerilen segment sayısı**: 5-10 (toplam 60-125 saniye video).
- **Tahmini üretim süresi**: 300 frame ~ 2-3 dakika (GPU 0, fp16).
- **Toplam VRAM kullanımı**: ~4-5 GB (T2V ~3 GB + BLIP ~1 GB).

---

## 🐞 Bilinen Sorunlar ve Çözümleri

| Sorun | Çözüm |
|-------|--------|
| `CUDA out of memory` | `DEFAULT_NUM_FRAMES`'i düşürün (ör. 200). |
| `BLIP processor not found` | Model indirilmediyse, `download.py`'yi tekrar çalıştırın. |
| `Ollama connection refused` | `ollama serve` çalışıyor mu kontrol edin. |
| `FFmpeg not found` | FFmpeg'i PATH'e ekleyin veya doğrudan `C:\ffmpeg\bin` kopyalayın. |
| `TUI donuyor` | Çok uzun log satırlarını temizleyin (CTRL+L). |

---

## 🔧 Özel Ayarlar (config.py)

| Değişken | Açıklama | Varsayılan |
|----------|----------|------------|
| `DEFAULT_NUM_FRAMES` | Segment başına kare sayısı | 300 |
| `DEFAULT_FPS` | Saniyedeki kare sayısı | 24 |
| `T2V_DEVICE` | Text-to-Video GPU'su | `cuda:0` |
| `I2T_DEVICE` | Image-to-Text GPU'su | `cuda:1` |
| `OLLAMA_URL` | Ollama sunucu adresi | `http://localhost:11434/api` |

---

## 📜 Lisans

Bu proje **MIT Lisansı** ile lisanslanmıştır.  
Ticari veya özel kullanımda herhangi bir kısıtlama yoktur.

---

## 🤝 Katkıda Bulunma

1. Bu depoyu forklayın.
2. Yeni bir branch oluşturun (`git checkout -b feature/amazing`).
3. Değişikliklerinizi commit edin (`git commit -m 'Harika bir özellik eklendi'`).
4. Branch'inizi push edin (`git push origin feature/amazing`).
5. Bir Pull Request açın.

---

## 📞 İletişim

- GitHub: [@metatronslove](https://github.com/metatronslove)
- Proje Adresi: [https://github.com/metatronslove/img2txt2mp4-co-ai-ui4win11-july2026](https://github.com/metatronslove/img2txt2mp4-co-ai-ui4win11-july2026)

---

**⭐ Bu projeyi beğendiyseniz yıldız vermeyi unutmayın!**  
**Sorunlarınız için Issues bölümünü kullanabilirsiniz.**

---
