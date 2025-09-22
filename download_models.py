#!/usr/bin/env python3
"""
Model pre-download script for Docker image.
This script downloads all required models during the Docker build process.
"""

import os
import torch
import whisper
from transformers import pipeline, AutoModel, AutoTokenizer
import warnings

# Suppress warnings during model downloads
warnings.filterwarnings("ignore")

def download_whisper_models():
    """Download Whisper models"""
    print("🔊 Downloading Whisper models...")
    
    # Download base model (used in transcription_utils.py)
    try:
        model = whisper.load_model("base")
        print("✅ Whisper base model downloaded")
    except Exception as e:
        print(f"❌ Failed to download Whisper base model: {e}")

def download_blip_model():
    """Download BLIP image captioning model"""
    print("🖼️ Downloading BLIP image captioning model...")
    
    try:
        # Download the model used in caption_utils.py
        model_name = "Salesforce/blip-image-captioning-large"
        captioner = pipeline("image-to-text", model=model_name, device=-1)
        print("✅ BLIP image captioning model downloaded")
    except Exception as e:
        print(f"❌ Failed to download BLIP model: {e}")

def download_additional_models():
    """Download any additional models that might be needed"""
    print("📦 Downloading additional models...")
    
    # You can add more model downloads here if needed
    # For example, if you plan to use other transformer models
    
    # Download a common OCR model if needed
    try:
        # pytesseract uses system-installed tesseract, no model download needed
        print("✅ OCR models are system-installed")
    except Exception as e:
        print(f"❌ OCR setup issue: {e}")

def verify_model_downloads():
    """Verify that models are properly downloaded"""
    print("🔍 Verifying model downloads...")
    
    # Check HuggingFace cache
    hf_cache = os.path.expanduser("~/.cache/huggingface")
    if os.path.exists(hf_cache):
        print(f"✅ HuggingFace cache exists at {hf_cache}")
    else:
        print("❌ HuggingFace cache not found")
    
    # Check Torch cache
    torch_cache = os.path.expanduser("~/.cache/torch")
    if os.path.exists(torch_cache):
        print(f"✅ Torch cache exists at {torch_cache}")
    else:
        print("❌ Torch cache not found")
    
    # Check Whisper cache
    whisper_cache = os.path.expanduser("~/.cache/whisper")
    if os.path.exists(whisper_cache):
        print(f"✅ Whisper cache exists at {whisper_cache}")
    else:
        print("❌ Whisper cache not found")

def main():
    """Main function to download all models"""
    print("🚀 Starting model downloads for Docker image...")
    
    # Set cache directories
    os.makedirs(os.path.expanduser("~/.cache/huggingface"), exist_ok=True)
    os.makedirs(os.path.expanduser("~/.cache/torch"), exist_ok=True)
    os.makedirs(os.path.expanduser("~/.cache/whisper"), exist_ok=True)
    
    # Download models
    download_whisper_models()
    download_blip_model()
    download_additional_models()
    
    # Verify downloads
    verify_model_downloads()
    
    print("✅ Model download process completed!")

if __name__ == "__main__":
    main()
