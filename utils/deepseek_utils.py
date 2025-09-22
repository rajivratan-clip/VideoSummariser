import os
import requests

def build_deepseek_prompt(user_prompt, transcript_text, visual_text, major_text, minor_text):
    return f"""
You are an expert at synthesizing information to create a video summary.

**1. Title/User Context:**
"{user_prompt}"

**2. Audio Transcript:**
"{transcript_text or 'None'}"

**3. Visual Descriptions:**
"{visual_text}"

**4. On-Screen Text:**
- Major: "{major_text or 'None'}"
- Minor: "{minor_text or 'None'}"

TASK:
Create a comprehensive summary of the video. Pay special attention to visual descriptions,
on-screen text, and transcript to infer product names, brands, or features.
"""

def call_deepseek(prompt):
    api_key = os.getenv("DEEPSEEK_API_KEY")
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
    payload = {
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 500,
        "temperature": 0.5
    }
    response = requests.post("https://api.deepseek.com/chat/completions", headers=headers, json=payload)
    response.raise_for_status()
    return response.json()['choices'][0]['message']['content']
