import os
import logging
import torch
import gc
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
        self.last_frame_caption = ""

    def run(self, positive_prompt, negative_prompt,
            start_image_path=None, char_image_paths=None,
            num_frames=DEFAULT_NUM_FRAMES, fps=DEFAULT_FPS,
            height=240, width=240):
        self.log_callback("🚀 İş akışı başlatıldı.")
        self.status_callback("Görsel betimleme yapılıyor...")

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
        total = len(sub_prompts)

        for i, sub_prompt in enumerate(sub_prompts, start=0):
            final_prompt = sub_prompt
            if self.last_frame_caption:
                final_prompt = f"Önceki sahnenin son görüntüsü: {self.last_frame_caption}. Bu sahne, o görüntünün hemen devamıdır. {sub_prompt}"
                self.log_callback(f"🔗 Önceki segment son kare betimlemesi prompt'a eklendi.")

            self.status_callback(f"Segment {i+1}/{total} üretiliyor (GPU 0)...")
            self.log_callback(f"🎬 Segment {i+1}: {final_prompt[:80]}...")

            try:
                frames = self.video_gen.generate_segment(
                    prompt=final_prompt,
                    negative_prompt=negative_prompt,
                    num_frames=num_frames,
                    fps=fps,
                    height=height,
                    width=width
                )
                seg_filename = generate_segment_name(i)
                seg_path = os.path.join(SEGMENTS_DIR, seg_filename)
                save_frames_as_video(frames, seg_path, fps)
                segment_files.append(seg_path)
                self.log_callback(f"✅ Segment {i+1} kaydedildi: {seg_filename}")

                if i < total - 1 and frames:
                    last_frame = frames[-1]
                    caption = self.captioner.generate_caption(last_frame)
                    if caption:
                        self.last_frame_caption = caption
                        self.log_callback(f"📷 Son kare betimlendi: {caption[:100]}...")
                    else:
                        self.last_frame_caption = ""

                self.progress_callback(i+1, total)
                torch.cuda.empty_cache()
                gc.collect()
            except Exception as e:
                self.log_callback(f"❌ Segment {i+1} üretilemedi: {e}")
                self.status_callback("Hata!")
                for f in segment_files:
                    if os.path.exists(f):
                        try: os.remove(f)
                        except: pass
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
