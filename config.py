import os
import torch

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

T2V_MODEL_ID = "ali-vilab/text-to-video-ms-1.7b"
T2V_MODEL_PATH = os.path.join(BASE_DIR, "models", "ali-vilab-text-to-video-ms-1.7b")

I2T_MODEL_ID = "Salesforce/blip-image-captioning-base"
I2T_MODEL_PATH = os.path.join(BASE_DIR, "models", "blip-image-captioning-base")

# GPU zorunlu, CPU modu yok!
if not torch.cuda.is_available():
    raise RuntimeError("❌ GPU bulunamadi! Bu uygulama sadece CUDA GPU ile calisir.")

if torch.cuda.device_count() < 2:
    raise RuntimeError(f"❌ En az 2 GPU gerekli! Mevcut: {torch.cuda.device_count()}")

T2V_DEVICE = "cuda:0"
I2T_DEVICE = "cuda:1"

print(f"✅ GPU'lar: 0 = {torch.cuda.get_device_name(0)}, 1 = {torch.cuda.get_device_name(1)}")

SEGMENTS_DIR = os.path.join(BASE_DIR, "segments")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(SEGMENTS_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

OLLAMA_URL = "http://localhost:11434/api"
DEFAULT_NUM_FRAMES = 300
DEFAULT_FPS = 24
