import torch
from transformers import pipeline

captioner = pipeline("image-to-text", model="Salesforce/blip-image-captioning-large",
                     device=0 if torch.cuda.is_available() else -1)

def generate_captions(frame_paths):
    descriptions = []
    for path in frame_paths:
        try:
            desc = captioner(path)[0]['generated_text']
            descriptions.append(desc)
        except Exception:
            continue
    return ". ".join(descriptions)
