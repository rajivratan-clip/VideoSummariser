from yt_dlp import YoutubeDL
import os
import cv2
from moviepy.editor import VideoFileClip

# Download YouTube video
def download_youtube_video(url: str, download_dir: str) -> str:
    os.makedirs(download_dir, exist_ok=True)
    output_path = os.path.join(download_dir, "downloaded_video.mp4")
    ydl_opts = {"outtmpl": output_path, "quiet": True}
    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    return output_path

# Get actual YouTube video title
def get_youtube_title(url: str) -> str:
    ydl_opts = {'quiet': True}
    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        return info.get('title', 'YouTube Video')

# Sample video frames
def sample_frames(video_path: str, frame_dir: str, interval_sec: int = 2):
    import os
    from PIL import Image
    os.makedirs(frame_dir, exist_ok=True)
    vidcap = cv2.VideoCapture(video_path)
    fps = vidcap.get(cv2.CAP_PROP_FPS)
    frame_interval = int(fps * interval_sec)
    frame_paths, frame_count, saved_count = [], 0, 0
    while True:
        success, image = vidcap.read()
        if not success:
            break
        if frame_count % frame_interval == 0:
            frame_filename = os.path.join(frame_dir, f"frame_{saved_count}.jpg")
            Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB)).save(frame_filename)
            frame_paths.append(frame_filename)
            saved_count += 1
        frame_count += 1
    vidcap.release()
    return frame_paths

# Extract audio
def extract_audio(video_path: str, audio_path: str):
    clip = VideoFileClip(video_path)
    clip.audio.write_audiofile(audio_path, codec='pcm_s16le', fps=16000)
