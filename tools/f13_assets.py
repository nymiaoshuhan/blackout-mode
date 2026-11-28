"""Generate every F13 graphic the demo uses (app guide cards, board map, slide figures).

Reads F13_API_KEY / F13_BASE_URL from ../.env, writes SVGs (and PNG photos where asked) to
assets/f13/ and copies the app ones to app/static/f13/. Skips files that already exist, so it
can be re-run after a failure. Usage: python tools/f13_assets.py [name ...]
"""
import base64
import json
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "assets" / "f13"
APP = REPO / "app" / "static" / "f13"

ASSETS = {
    # App: one illustration per offline guide card (show_guide topics), plus the board map.
    "guide_flood":        ("a flooded village street with brown water up to the doors of parked cars", {}, True),
    "guide_fire":         ("a burning house with flames and smoke coming out of the roof", {}, True),
    "guide_earthquake":   ("a cracked brick wall after an earthquake", {}, True),
    "guide_storm":        ("a tree bending in a strong storm with rain", {}, True),
    "guide_power_outage": ("a lit candle and a flashlight on a wooden table", {}, True),
    "guide_gas_leak":     ("a kitchen gas stove with an open gas knob", {}, True),
    "guide_bleeding":     ("a red first aid kit, open, with bandages", {}, True),
    "guide_cpr":          ("a person doing CPR chest compressions on another person lying on the floor", {}, True),
    "guide_shelters":     ("an emergency shelter in a school gym with camp beds and blankets", {}, True),
    "map_ahr":            ("map of the district of Ahrweiler in Germany with the Ahr river and Altenahr, Dernau, "
                           "Mayschoß and Bad Neuenahr-Ahrweiler marked", {}, True),
    # Slides and video.
    "flow_product":       ("flowchart of how Blackout Mode works: a person in a flood types or says one panicked message "
                           "-> a 1.2 GB model on the phone, with no internet, chooses actions -> 112 call script read aloud "
                           "in German -> SMS to family -> SOS packet over mesh radio -> rescue post board with a map -> "
                           "when a satellite uplink exists, Gemini 4 writes the situation report", {}, False),
    "flow_training":      ("flowchart of how we trained the model: 40 hand-written examples and rules -> teacher model "
                           "GLM-5.3 writes 1,000 training examples -> validator removes wrong examples -> distil labs "
                           "fine-tunes Qwen3.5-2B -> score on 182 held-out messages -> convert to a 1.2 GB GGUF file -> "
                           "runs offline on a laptop GPU in 0.6 seconds -> look at mistakes and iterate", {}, False),
    "sequence_sos":       ("sequence diagram: Person sends panicked message to Phone; Phone runs on-device model; Phone "
                           "shows 112 call script to Person; Person calls 112; Phone sends SOS packet to Mesh radio; Mesh "
                           "radio forwards packet to Rescue post; Rescue post asks Gemini 4 for situation report; Gemini 4 "
                           "returns priorities to Rescue post", {}, False),
    "chart_scores":       ("horizontal bar chart of accuracy on 182 held-out emergency messages: Qwen3.5-2B fine-tuned "
                           "(1.2 GB, offline) 0.904, GLM-5.3 teacher (cloud) 0.891, Gemini 3.8 Flash (cloud) 0.835, "
                           "Qwen3-0.6B fine-tuned 0.787, GPT-6.2 Sol (cloud) 0.600, Qwen3.5-2B untrained 0.383, "
                           "Qwen3-0.6B untrained 0.270", {}, False),
    "matrix_channels":    ("2x2 matrix of emergency channels by whether they work without internet and whether AI helps: "
                           "works offline and AI helps: 112 call script, mesh radio SOS; works offline and AI does not "
                           "help: flashlight, battery saver; needs internet and AI helps: cloud chatbots; needs internet "
                           "and AI does not help: emergency apps like nora", {}, False),
    "hero_phone":         ("a smartphone in a hand in heavy rain at night, its screen glowing red with an SOS alert",
                           {"photo": True}, False),
    "hero_rescue":        ("a rescue boat with two firefighters in orange suits in a flooded village street",
                           {"photo": True}, False),
    "drawing_lora":       ("a small handheld LoRa mesh radio with a short antenna", {"labels": True}, False),
}

UNSAFE = re.compile(r"(?i)<script|\bon\w+\s*=|<foreignObject|(?:href|src)\s*=\s*[\"'](?:https?:|javascript:)")


def load_env():
    env = REPO / ".env"
    for line in env.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


def draw(name, prompt, extra, for_app):
    svg_path = OUT / f"{name}.svg"
    if not svg_path.exists():
        body = json.dumps({"model": os.environ.get("F13_MODEL", "espresso"),
                           "messages": [{"role": "user", "content": prompt}], **extra}).encode()
        request = urllib.request.Request(
            os.environ["F13_BASE_URL"].rstrip("/") + "/chat/completions", body,
            {"Authorization": f"Bearer {os.environ['F13_API_KEY']}", "Content-Type": "application/json"})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(request, timeout=300) as response:
                    reply = json.load(response)
                break
            except urllib.error.HTTPError as err:
                detail = err.read().decode(errors="replace")[:200]
                if err.code in (429, 502, 504) and attempt < 3:
                    time.sleep(int(err.headers.get("Retry-After", 2)) + attempt * 2)
                    continue
                return f"{name}: FAILED {err.code} {detail}"
        svg = reply["choices"][0]["message"]["content"]
        if UNSAFE.search(svg):
            return f"{name}: REJECTED, SVG contains scripts or external references"
        svg_path.write_text(svg, encoding="utf-8")
        photo = (reply.get("generated_image") or {}).get("image", {}).get("b64_json")
        if photo:
            (OUT / f"{name}.png").write_bytes(base64.b64decode(photo))
    if for_app:
        APP.mkdir(parents=True, exist_ok=True)
        shutil.copy(svg_path, APP / svg_path.name)
    return f"{name}: ok ({svg_path.stat().st_size // 1024} KB{', +png' if (OUT / f'{name}.png').exists() else ''})"


if __name__ == "__main__":
    load_env()
    OUT.mkdir(parents=True, exist_ok=True)
    wanted = sys.argv[1:] or list(ASSETS)
    with ThreadPoolExecutor(max_workers=2) as pool:  # F13 allows 2 requests per second per user
        for line in pool.map(lambda n: draw(n, *ASSETS[n]), wanted):
            print(line, flush=True)
