import whisper
import torch
from youtube_transcript_api import YouTubeTranscriptApi

def transcribe_audio(audio_path):
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = whisper.load_model("base", device=device)
    result = model.transcribe(audio_path)
    return result["text"].strip()

def fetch_youtube_captions(url):
    try:
        video_id = url.split("v=")[-1].split("&")[0]
        transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=['en'])
        return " ".join([item["text"] for item in transcript])
    except Exception:
        return None
