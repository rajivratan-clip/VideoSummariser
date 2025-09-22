import pytesseract
import pandas as pd
from PIL import Image

def advanced_ocr_on_frame(frame_path):
    try:
        ocr_data = pytesseract.image_to_data(Image.open(frame_path), output_type=pytesseract.Output.DICT)
        df = pd.DataFrame(ocr_data)
        df = df[df.conf > 50]
        df = df[df.text.str.strip().astype(bool)]
        if df.empty:
            return "", ""
        df['area'] = df['width'] * df['height']
        major_text_threshold = df['area'].quantile(0.75)
        major_texts = df[df['area'] >= major_text_threshold]['text'].tolist()
        minor_texts = df[df['area'] < major_text_threshold]['text'].tolist()
        return " ".join(major_texts), " ".join(minor_texts)
    except Exception:
        return "", ""

def run_ocr_on_frames(frame_paths):
    major_texts, minor_texts = [], []
    for frame in frame_paths:
        major, minor = advanced_ocr_on_frame(frame)
        if major:
            major_texts.append(major)
        if minor:
            minor_texts.append(minor)
    return ". ".join(set(major_texts)), ". ".join(set(minor_texts))
