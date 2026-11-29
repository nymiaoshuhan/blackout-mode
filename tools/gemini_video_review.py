"""Have Gemini watch and listen to the rendered video and report problems with timestamps.

Usage: python tools/gemini_video_review.py video/out/blackout-mode-vo.mp4 ["extra question"]
Reads GEMINI_API_KEY from .env. Uploads only the given video (Gemini Files API) and deletes it afterwards.
"""
import os
import sys
import time
from pathlib import Path

from google import genai

REPO = Path(__file__).resolve().parent.parent
MODEL = os.environ.get("REVIEW_MODEL", "gemini-4-neon")

ASK = """You are reviewing a 2-minute hackathon demo video with an English voiceover. Watch the picture AND listen to the audio.
Project: Blackout Mode, an offline emergency assistant. A fine-tuned 1.2 GB Qwen3.5-2B model runs on the device with
no internet and turns one typed English message into phone actions; a "Germany pack" adds checked German 112 phrases.

Report, each item with a timestamp (mm:ss):
1. Sync: places where the narration describes something that is not on screen at that moment, or comes too early/late.
2. Contradictions: anything the narration says that the screen or captions contradict (numbers, actions, claims).
3. Audio: mispronunciations, clipped words, odd pauses, volume jumps, lines that overlap or cut off.
4. Wording: lines that sound robotic, salesy or AI-written; suggest a plainer rewrite of the same length or shorter.
5. Unsupported or overstated claims.
Then list the 5 most important fixes, ranked. Be blunt and specific. Do not praise."""


def load_env():
    for line in (REPO / ".env").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    load_env()
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    video = client.files.upload(file=sys.argv[1])
    try:
        while video.state.name == "PROCESSING":
            time.sleep(3)
            video = client.files.get(name=video.name)
        if video.state.name != "ACTIVE":
            sys.exit(f"upload failed: {video.state.name}")
        prompt = ASK + ("\n\nAlso: " + sys.argv[2] if len(sys.argv) > 2 else "")
        reply = client.models.generate_content(model=MODEL, contents=[video, prompt])
        print(reply.text)
    finally:
        client.files.delete(name=video.name)


if __name__ == "__main__":
    main()
