"""Ask Gemini 4 to review screenshots or video frames like a hackathon jury.

Usage: python tools/gemini_review.py "<what to review and why>" image1.png [image2.png ...]
Reads GEMINI_API_KEY from ../.env. Prints the review; nothing is uploaded except the images given.
"""
import base64
import json
import os
import sys
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MODEL = os.environ.get("REVIEW_MODEL", "gemini-4-neon")

JURY = (
    "You are a strict jury member at the Big Berlin Hack, judging the distil labs 'Going Offline' track: "
    "technical execution 40% (working demo, measured improvement over the base model), real-world usefulness 30%, "
    "creativity 30%. The project, Blackout Mode, is an emergency assistant whose fine-tuned 1.2 GB Qwen3.5-2B model "
    "runs on the device with no internet and turns one panicked message into phone actions (112 call script, SOS with "
    "location, official guide cards, flashlight SOS, battery saver, check-in timer). Review what you are shown. Be "
    "blunt and specific: for each image list what works, what confuses or weakens it, and concrete fixes (wording, "
    "layout, order, missing proof). Flag any claim that is unsupported or overstated. End with the 5 most important "
    "changes, ranked."
)


def load_env():
    for line in (REPO / ".env").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    load_env()
    content = [{"type": "text", "text": sys.argv[1]}]
    for path in sys.argv[2:]:
        data = base64.b64encode(Path(path).read_bytes()).decode()
        content.append({"type": "text", "text": f"Image: {Path(path).name}"})
        content.append({"type": "image_url", "image_url": {"url": f"data:image/png;base64,{data}"}})
    body = {"model": MODEL, "messages": [{"role": "system", "content": JURY}, {"role": "user", "content": content}]}
    request = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", json.dumps(body).encode(),
        {"Content-Type": "application/json", "Authorization": f"Bearer {os.environ['GEMINI_API_KEY']}"})
    with urllib.request.urlopen(request, timeout=300) as response:
        reply = json.load(response)
    print(reply["choices"][0]["message"]["content"])


if __name__ == "__main__":
    main()
