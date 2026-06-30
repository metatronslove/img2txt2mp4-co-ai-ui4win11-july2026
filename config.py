import os
import torch

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

T2V_MODEL_ID = "ali-vilab/text-to-video-ms-1.7b"
T2V_MODEL_PATH = os.path.join(BASE_DIR, "models", "ali-vilab-text-to-video-ms-1.7b")

# Image-to-Text Modeli (KÜÇÜK, ~1 GB)
I2T_MODEL_ID = "Salesforce/blip-image-captioning-base"
I2T_MODEL_PATH = os.path.join(BASE_DIR, "models", "blip-image-captioning-base")

# GPU atamalari
if torch.cuda.is_available():
    T2V_DEVICE = "cuda:0"
    I2T_DEVICE = "cuda:1"
    print(f"✅ GPU'lar algilandi: GPU 0 = {torch.cuda.get_device_name(0)}, GPU 1 = {torch.cuda.get_device_name(1)}")
else:
    T2V_DEVICE = "cpu"
    I2T_DEVICE = "cpu"
    print("⚠️ GPU bulunamadi, CPU modunda calisilacak.")

SEGMENTS_DIR = os.path.join(BASE_DIR, "segments")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(SEGMENTS_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

OLLAMA_URL = "http://localhost:11434/api"
DEFAULT_NUM_FRAMES = 300
DEFAULT_FPS = 24
