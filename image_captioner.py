import torch
from transformers import BlipProcessor, BlipForConditionalGeneration
from PIL import Image
from config import I2T_MODEL_PATH, I2T_DEVICE
import logging

logger = logging.getLogger(__name__)

class ImageCaptioner:
    def __init__(self):
        self.device = I2T_DEVICE
        logger.info(f"BLIP modeli {self.device} uzerinde yukleniyor...")
        dtype = torch.float16 if "cuda" in self.device else torch.float32
        self.processor = BlipProcessor.from_pretrained(I2T_MODEL_PATH)
        self.model = BlipForConditionalGeneration.from_pretrained(
            I2T_MODEL_PATH,
            torch_dtype=dtype
        ).to(self.device)
        self.model.eval()

    def generate_caption(self, image_input, max_length=60):
        try:
            if isinstance(image_input, str):
                image = Image.open(image_input).convert("RGB")
            elif isinstance(image_input, Image.Image):
                image = image_input.convert("RGB")
            else:
                raise TypeError("image_input must be str (path) or PIL.Image")
            inputs = self.processor(image, return_tensors="pt").to(self.device)
            out = self.model.generate(
                **inputs,
                max_length=max_length,
                num_beams=4,
                temperature=0.7,
                repetition_penalty=1.2
            )
            return self.processor.decode(out[0], skip_special_tokens=True)
        except Exception as e:
            logger.error(f"BLIP hatasi: {e}")
            return None

    def caption_multiple(self, image_paths):
        captions = []
        for path in image_paths:
            cap = self.generate_caption(path)
            if cap:
                captions.append(cap)
        return " ".join(captions) if captions else ""
