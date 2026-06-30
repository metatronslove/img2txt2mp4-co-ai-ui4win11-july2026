import os
import time
import warnings
from huggingface_hub import snapshot_download
from config import T2V_MODEL_ID, T2V_MODEL_PATH, I2T_MODEL_ID, I2T_MODEL_PATH

os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "1"
warnings.filterwarnings("ignore", category=UserWarning, module="huggingface_hub")

def download_model(repo_id, target_dir, desc):
    print(f"\n{'='*60}")
    print(f"   {desc} indiriliyor...")
    print(f"   Model ID: {repo_id}")
    print(f"   Hedef: {target_dir}")
    print(f"{'='*60}")
    os.makedirs(target_dir, exist_ok=True)
    attempt = 0
    while True:
        attempt += 1
        try:
            print(f"\n[Deneme #{attempt}] Kalan dosyalar kontrol ediliyor...")
            snapshot_download(
                repo_id=repo_id,
                local_dir=target_dir,
                max_workers=1,
                resume_download=True,
                ignore_patterns=["*.safetensors", "*.bin"]  # Büyük dosyaları atla
            )
            print(f"\n[BAŞARILI] {desc} tamamlandi!")
            break
        except Exception as e:
            print(f"\n[HATA] {e}")
            time.sleep(10)

def check_and_download_all():
    if not os.path.exists(T2V_MODEL_PATH) or not os.listdir(T2V_MODEL_PATH):
        download_model(T2V_MODEL_ID, T2V_MODEL_PATH, "Text-to-Video (ali-vilab)")
    else:
        print(f"✅ Text-to-Video modeli mevcut: {T2V_MODEL_PATH}")

    if not os.path.exists(I2T_MODEL_PATH) or not os.listdir(I2T_MODEL_PATH):
        download_model(I2T_MODEL_ID, I2T_MODEL_PATH, "Image-to-Text (BLIP-base)")
    else:
        print(f"✅ Image-to-Text modeli mevcut: {I2T_MODEL_PATH}")

if __name__ == "__main__":
    check_and_download_all()
    print("\nTum modeller hazir.")
