"""Generate the video narration with Gradium TTS.

Usage (repo root):  python tools/voiceover.py            # all lines
                    python tools/voiceover.py demo_3     # one line

Reads GRADIUM_API_KEY from .env. Writes video/public/audio/<id>.wav and
video/public/audio/narration.json ({id: {scene, at, seconds}}), which
video/src/Video.tsx uses to place each line. Each line must end before its
slot does; the script reports any that run over.
"""
import array
import json
import os
import sys
import wave
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "video" / "public" / "audio"
URL = "https://api.gradium.ai/api/speech/tts"
VOICE = "dME3IWyZBvmh1n1q"  # Toby, British English (ranked most human of 7 catalog voices by a Gemini listening test)

# (id, scene, start second within the scene, slot length in seconds, text)
# Scene lengths: hook 11, idea 10, demo 22, compare 18, chart 14, build 14, grounding 8, phones 13, close 9 (119 s).
# Written to be spoken: short sentences, contractions, first person, no slogans.
# "112" is written "one-one-two" so it is read as the number people dial.
LINES = [
    ("hook", "hook", 0.3, 10.4,
     "In January, fifty thousand homes in Berlin lost power for up to five days. The phone network went with it. "
     "Now your roommate collapses, and you don't speak German."),
    ("idea", "idea", 0.2, 9.5,
     "So we built Blackout Mode. Type what's happening in English. "
     "A small offline model picks the actions. A German phrase pack covers the one-one-two call."),
    # Demo clip: message sent at 3 s, SOS countdown 4-8.5 s, SOS queued at 9 s, German card scrolls 12-24 s.
    ("demo_1", "demo", 0.2, 2.9,
     "Wi-Fi's off. I send one message."),
    ("demo_2", "demo", 3.3, 5.0,
     "It writes an SOS with my location, and gives me five seconds to cancel."),
    ("demo_2b", "demo", 8.9, 2.2,
     "No signal, so it waits."),
    ("demo_3", "demo", 11.2, 6.4,
     "Then the German for the call. Every phrase is pre-recorded, so I can play it out loud, offline."),
    ("demo_4", "demo", 18.0, 3.6,
     "Not a single byte went to the internet."),
    # Compare clip: answers at 4 s; untrained lane shows "15 Personen" 5-7 s, "3 problems" from 8 s; scorecard at 8.5 s.
    ("compare_1", "compare", 0.2, 4.5,
     "Same message on three phones: a power cut, and eight percent battery."),
    ("compare_2", "compare", 4.8, 7.6,
     "The untrained model calls one-one-two over a power cut, invents fifteen people, "
     "and turns on an SOS light."),
    ("compare_3", "compare", 12.6, 5.0,
     "Ours does exactly what's needed: the power-cut guide, and battery saver."),
    # Chart: pills at 5 s (0.38 -> 0.90), 7 s (level with its teacher), 9 s (above Gemini and GPT).
    ("chart", "chart", 0.4, 13.0,
     "We tested every model on a hundred and eighty-two messages they'd never seen. "
     "Training took our small model from point three eight to point nine: "
     "level with the big teacher model, and ahead of the cloud models we tried."),
    # Build: pipeline cards 1-4 s, "measured, not assumed" 5-7 s, MODEL.md line at 8.5 s.
    ("build", "build", 0.3, 13.2,
     "We wrote twenty examples by hand. A teacher model grew them into a thousand, and a checker threw out the bad ones. "
     "We froze the test set before training, and every new version has to pass the same quality gate before it ships."),
    ("grounding", "grounding", 0.2, 7.4,
     "It's grounded in a real outage, official German and Red Cross guidance, and thirty real disaster texts."),
    # Phones: measured row at 0.8 s, estimates 3-5 s, scale row from 7 s.
    ("phones", "phones", 0.3, 12.4,
     "Built for phones. Without a GPU, it needs two gigabytes and writes an SOS in under five seconds. "
     "Recent iPhones and Androids should do the same. A new country just needs a new phrase pack."),
    ("close", "close", 0.3, 8.2,
     "Blackout Mode. A prototype, not a replacement for one-one-two. But when the network's gone, it still knows what to do."),
]


def api_key() -> str:
    key = os.environ.get("GRADIUM_API_KEY")
    if not key:
        for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
            if line.startswith("GRADIUM_API_KEY="):
                key = line.split("=", 1)[1].strip()
    if not key:
        sys.exit("GRADIUM_API_KEY missing (set it in .env)")
    return key


def synth(text: str, path: Path, key: str, speed: float = 0.0, voice: str = VOICE, config: dict | None = None) -> float:
    body = {"text": text, "voice_id": voice, "output_format": "wav", "only_audio": True}
    config = dict(config or {})
    if speed:
        config["padding_bonus"] = speed
    if config:
        body["json_config"] = json.dumps(config)
    r = requests.post(URL, json=body, headers={"x-api-key": key}, timeout=120)
    if r.status_code != 200:
        sys.exit(f"Gradium {r.status_code}: {r.text[:300]}")
    # Streamed WAV: the header's length fields are placeholders, so rewrite it.
    raw = r.content
    fmt = raw.index(b"fmt ") + 8
    channels = int.from_bytes(raw[fmt + 2:fmt + 4], "little")
    rate = int.from_bytes(raw[fmt + 4:fmt + 8], "little")
    width = int.from_bytes(raw[fmt + 14:fmt + 16], "little") // 8
    pcm = raw[raw.index(b"data") + 8:]
    pcm = pcm[: len(pcm) - len(pcm) % (channels * width)]
    if width == 2:  # trim trailing silence (keep 0.15 s) so lengths measure speech, not padding
        samples = array.array("h", pcm)
        last = len(samples) - 1
        while last > 0 and abs(samples[last]) < 400:
            last -= 1
        keep = min(len(samples), last + 1 + int(0.15 * rate) * channels)
        keep -= keep % channels
        pcm = samples[:keep].tobytes()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(width)
        w.setframerate(rate)
        w.writeframes(pcm)
    return len(pcm) / (channels * width * rate)


def main() -> None:
    key = api_key()
    OUT.mkdir(parents=True, exist_ok=True)
    meta_path = OUT / "narration.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    args = sys.argv[1:]
    voice = VOICE
    if "--voice" in args:  # python tools/voiceover.py --voice <uid> [line ids]
        i = args.index("--voice")
        voice = args[i + 1]
        del args[i:i + 2]
    only = set(args)
    for lid, scene, at, slot, text in LINES:
        if only and lid not in only:
            continue
        path = OUT / f"{lid}.wav"
        secs = synth(text, path, key, voice=voice)
        if secs > slot:  # one retry, a little faster
            secs = synth(text, path, key, speed=-1.0, voice=voice)
        meta[lid] = {"scene": scene, "at": at, "seconds": round(secs, 2)}
        flag = "OVER" if secs > slot else "ok"
        print(f"{lid:8} {secs:5.1f}s / slot {slot:4.1f}s  {flag}")
    meta = {lid: meta[lid] for lid, *_ in LINES if lid in meta}  # keep script order, drop removed lines
    meta_path.write_text(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
