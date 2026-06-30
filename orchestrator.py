import os
import logging
import torch
from config import SEGMENTS_DIR, OUTPUT_DIR, DEFAULT_NUM_FRAMES, DEFAULT_FPS
from utils import save_frames_as_video, concat_videos, generate_segment_name
from video_generator import VideoGenerator
from ollama_client import get_sub_prompts
from image_captioner import ImageCaptioner

logger = logging.getLogger(__name__)

class Orchestrator:
    def __init__(self, status_callback=None, log_callback=None, progress_callback=None):
        self.status_callback = status_callback or (lambda s: None)
        self.log_callback = log_callback or (lambda s: None)
        self.progress_callback = progress_callback or (lambda c, t: None)
        self.video_gen = VideoGenerator()
        self.captioner = ImageCaptioner()

    def run(self, positive_prompt, negative_prompt,
            start_image_path=None, char_image_paths=None,
            num_frames=DEFAULT_NUM_FRAMES, fps=DEFAULT_FPS,
            height=240, width=240):
        self.log_callback("🚀 İş akışı başlatıldı.")
        self.status_callback("Görsel betimleme yapılıyor...")

        # Görsel betimlemeleri prompta ekle (GPU 1'de çalışır)
        visual_context = ""
        if start_image_path:
            cap = self.captioner.generate_caption(start_image_path)
            if cap:
                visual_context += f" Başlangıç sahnesi: {cap}. "
                self.log_callback(f"📷 Başlangıç görseli betimlendi: {cap[:100]}...")
        if char_image_paths:
            cap = self.captioner.caption_multiple(char_image_paths)
            if cap:
                visual_context += f" Karakterler: {cap}. "
                self.log_callback(f"📷 Karakter görselleri betimlendi: {cap[:100]}...")
        if visual_context:
            positive_prompt = visual_context + " " + positive_prompt

        self.status_callback("Ollama ile alt-promptlar oluşturuluyor...")
        try:
            sub_prompts = get_sub_prompts(positive_prompt, num_frames, fps)
            if not sub_prompts:
                raise RuntimeError("Ollama hiç alt-prompt döndürmedi.")
            self.log_callback(f"✅ {len(sub_prompts)} alt-prompt oluşturuldu.")
        except Exception as e:
            self.log_callback(f"❌ Ollama hatası: {e}")
            self.status_callback("Hata!")
            return

        segment_files = []
        last_latents = None
        total = len(sub_prompts)
        for i, sub_prompt in enumerate(sub_prompts, start=0):
            self.status_callback(f"Segment {i+1}/{total} üretiliyor (GPU 0)...")
            self.log_callback(f"🎬 Segment {i+1}: {sub_prompt[:50]}...")
            try:
                frames, last_latents = self.video_gen.generate_segment(
                    prompt=sub_prompt,
                    negative_prompt=negative_prompt,
                    num_frames=num_frames,
                    fps=fps,
                    height=height,
                    width=width,
                    latents=last_latents
                )
                seg_filename = generate_segment_name(i)
                seg_path = os.path.join(SEGMENTS_DIR, seg_filename)
                save_frames_as_video(frames, seg_path, fps)
                segment_files.append(seg_path)
                self.log_callback(f"✅ Segment {i+1} kaydedildi: {seg_filename}")
                self.progress_callback(i+1, total)
                torch.cuda.empty_cache()
            except Exception as e:
                self.log_callback(f"❌ Segment {i+1} üretilemedi: {e}")
                self.status_callback("Hata!")
                return

        if not segment_files:
            self.log_callback("❌ Hiç segment üretilemedi.")
            return

        self.status_callback("Segmentler birleştiriliyor...")
        self.log_callback("🧩 ffmpeg ile birleştirme başlıyor...")
        try:
            output_file = os.path.join(OUTPUT_DIR, "final_video.mp4")
            concat_videos(segment_files, output_file)
            self.log_callback(f"🎉 Final video oluşturuldu: {output_file}")
            self.status_callback("Tamamlandı!")
        except Exception as e:
            self.log_callback(f"❌ Birleştirme hatası: {e}")
            self.status_callback("Hata!")
