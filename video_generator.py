import torch
from diffusers import TextToVideoSDPipeline
from config import T2V_MODEL_PATH, T2V_DEVICE, DEFAULT_NUM_FRAMES, DEFAULT_FPS
import logging

logger = logging.getLogger(__name__)

class VideoGenerator:
    def __init__(self):
        self.device = T2V_DEVICE
        self.pipe = None
        self.load_model()

    def load_model(self):
        logger.info(f"Text-to-Video modeli {self.device} uzerinde yukleniyor...")
        dtype = torch.float16 if "cuda" in self.device else torch.float32
        self.pipe = TextToVideoSDPipeline.from_pretrained(
            T2V_MODEL_PATH,
            torch_dtype=dtype
        ).to(self.device)
        if "cuda" in self.device:
            self.pipe.enable_attention_slicing()
            self.pipe.enable_vae_slicing()
        logger.info("Model yuklendi.")

    def generate_segment(self, prompt, negative_prompt,
                         num_frames=DEFAULT_NUM_FRAMES, fps=DEFAULT_FPS,
                         height=240, width=240,
                         latents=None):
        if self.pipe is None:
            raise RuntimeError("Model yuklenmemis.")
        output = self.pipe(
            prompt=prompt,
            negative_prompt=negative_prompt,
            num_frames=num_frames,
            height=height,
            width=width,
            latents=latents,
            return_dict=True,
            output_type="pil"
        )
        return output.frames[0], output.latents
