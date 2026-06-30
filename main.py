import os
import sys
import subprocess
from config import T2V_MODEL_PATH, I2T_MODEL_PATH

def check_models():
    t2v_ok = os.path.exists(T2V_MODEL_PATH) and os.listdir(T2V_MODEL_PATH)
    i2t_ok = os.path.exists(I2T_MODEL_PATH) and os.listdir(I2T_MODEL_PATH)
    if not t2v_ok or not i2t_ok:
        print("Eksik model tespit edildi. Indirme baslatiliyor...")
        subprocess.run([sys.executable, "download.py"], check=True)
    else:
        print("Tum modeller mevcut.")

if __name__ == "__main__":
    check_models()
    from tui_app import VideoTUI
    VideoTUI().run()
