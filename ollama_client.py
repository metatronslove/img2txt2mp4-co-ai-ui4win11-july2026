import requests
import json
import re
from config import OLLAMA_URL

def get_active_model():
    try:
        resp = requests.get(f"{OLLAMA_URL}/tags", timeout=5)
        resp.raise_for_status()
        models = resp.json().get("models", [])
        if models:
            return models[0]["name"]
    except Exception as e:
        print(f"Ollama baglanti hatasi: {e}")
    return None

def get_sub_prompts(main_prompt, num_frames=300, fps=24):
    model = get_active_model()
    if not model:
        raise RuntimeError("Ollama calismiyor veya model yok. Lütfen 'ollama serve' ve bir model yukleyin.")
    duration = num_frames / fps
    system = f"""
You are an expert video scriptwriter. Split the following story into separate video scenes.
Each scene must be exactly {duration:.1f} seconds long, which corresponds to {num_frames} frames at {fps} fps.
Each sub-prompt should be a self-contained, descriptive prompt in English, suitable for a text-to-video model.
Ensure the scenes are chronologically ordered and maintain visual consistency.
Return only a JSON array of strings, e.g. ["scene1", "scene2", ...].
Do not include any other text or explanation.
"""
    payload = {
        "model": model,
        "prompt": f"{system}\n\nStory prompt: {main_prompt}",
        "stream": False,
        "options": {"temperature": 0.6}
    }
    try:
        resp = requests.post(f"{OLLAMA_URL}/generate", json=payload, timeout=120)
        resp.raise_for_status()
        data = resp.json()
        response_text = data.get("response", "")
        json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            prompts = json.loads(json_str)
            if isinstance(prompts, list) and all(isinstance(p, str) for p in prompts):
                return prompts
        raise ValueError("Ollama response did not contain a JSON list of strings.")
    except Exception as e:
        raise RuntimeError(f"Ollama request failed: {e}")
