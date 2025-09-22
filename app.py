from fastapi import FastAPI, UploadFile, File, Form
from pydantic import BaseModel
import shutil, os

from utils.video_utils import download_youtube_video, sample_frames, extract_audio, get_youtube_title
from utils.caption_utils import generate_blip_captions
from utils.ocr_utils import run_advanced_ocr
from utils.transcription_utils import transcribe_audio, fetch_youtube_captions
from utils.deepseek_utils import call_deepseek_api

from dotenv import load_dotenv
load_dotenv()
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not DEEPSEEK_API_KEY:
    raise EnvironmentError("Please set DEEPSEEK_API_KEY in .env or environment variables!")

app = FastAPI(title="Video Summarizer")

DOWNLOAD_DIR = "downloads"
FRAME_DIR = "video_frames"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)
os.makedirs(FRAME_DIR, exist_ok=True)

class VideoURLRequest(BaseModel):
    url: str

# ----------------- Local video endpoint -----------------
@app.post("/summarize/local-video/")
async def summarize_local_video(
    file: UploadFile = File(...),
    user_description: str = Form(None)   # optional user input
):
    video_path = os.path.join(DOWNLOAD_DIR, file.filename)
    with open(video_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    return await summarize_pipeline(video_path, local_user_description=user_description)

# ----------------- YouTube endpoint -----------------
@app.post("/summarize/youtube/")
async def summarize_youtube_video(request: VideoURLRequest):
    video_path = download_youtube_video(request.url, DOWNLOAD_DIR)
    return await summarize_pipeline(video_path, youtube_url=request.url)

# ----------------- Core pipeline -----------------
async def summarize_pipeline(video_path: str, youtube_url: str = None, local_user_description: str = None):
    # 1️⃣ Sample frames
    frame_paths = sample_frames(video_path, FRAME_DIR)

    # 2️⃣ BLIP captions
    visual_text = generate_blip_captions(frame_paths)

    # 3️⃣ OCR
    major_text, minor_text = run_advanced_ocr(frame_paths)

    # 4️⃣ Audio transcription
    audio_path = os.path.join(DOWNLOAD_DIR, "audio.wav")
    extract_audio(video_path, audio_path)
    transcript_text = transcribe_audio(audio_path)

    # 4b️⃣ Optional: YouTube captions override
    if youtube_url:
        yt_captions = fetch_youtube_captions(youtube_url)
        if yt_captions:
            transcript_text = yt_captions

    # 5️⃣ Determine user prompt
    if youtube_url:
        video_title = get_youtube_title(youtube_url)
        user_prompt = f"Video title from YouTube: {video_title}"
    else:
        user_prompt = local_user_description or "User uploaded video."

    # 6️⃣ Build DeepSeek prompt
    deepseek_prompt = f"""
    You are an expert at synthesizing information to create a video summary. If its a product video then make sure to mention the product skus if u find.

    1. User Context: {user_prompt}
    2. Audio Transcript: {transcript_text}
    3. Visual Descriptions: {visual_text}
    4. On-Screen Text:
        - Major: {major_text or 'None'}
        - Minor: {minor_text or 'None'}

    Generate a comprehensive summary, combining all sources.
    """

    # 7️⃣ Call DeepSeek
    final_summary = call_deepseek_api(deepseek_prompt, DEEPSEEK_API_KEY)
    return {"summary": final_summary}
