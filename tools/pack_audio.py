"""Record the Germany pack's fixed 112 phrases with Gradium TTS, so "Hear it in German" plays a natural voice offline.

Usage (repo root): python tools/pack_audio.py [--force]

Writes app/static/pack_audio/<slug>.wav and app/static/pack_audio/index.json ({sentence key: file name}).
The app splits each German phrase into sentences and plays the recording for each sentence it finds here;
sentences built from the message (street, room, floor) have no recording and use the phone's offline voice.
Keep SENTENCES in step with packPhrases() and PACK_SITUATIONS in app/index.html; the key rule (trim, drop
the final . ! or ?, lowercase) must match sayKey() there.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from voiceover import api_key, synth  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "app" / "static" / "pack_audio"
VOICE = "MxhgvuHuUER7qjmL"  # Jule, German

FIXED = ["Notfall!", "Ich spreche kein Deutsch.", "Mein Standort: siehe GPS.", "Sprechen Sie Englisch?",
         "Bitte schnell kommen.", "Ich bleibe am Telefon."]


def situations() -> list[str]:
    """The German words in PACK_SITUATIONS, read from the app so the two never drift apart."""
    html = (ROOT / "app" / "index.html").read_text(encoding="utf-8")
    block = html[html.index("const PACK_SITUATIONS = ["):]
    block = block[: block.index("];")]
    return [f"{word}." for word in re.findall(r'^\s*\[/.*/i, "([^"]+)"', block, re.M)]


def key(sentence: str) -> str:
    return re.sub(r"[.!?]+$", "", sentence.strip()).lower()


def slug(sentence: str) -> str:
    plain = sentence.lower().translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"}))
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-")


def main() -> None:
    force = "--force" in sys.argv
    sentences = FIXED + situations() + [f"{n} Personen." for n in range(2, 21)]
    OUT.mkdir(parents=True, exist_ok=True)
    gradium = api_key()
    index = {}
    for sentence in sentences:
        name = f"{slug(sentence)}.wav"
        path = OUT / name
        if force or not path.exists():
            secs = synth(sentence, path, gradium, voice=VOICE, config={"rewrite_rules": "de"})
            print(f"{secs:4.1f}s  {sentence}")
        index[key(sentence)] = name
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(index)} sentences in {OUT / 'index.json'}")


if __name__ == "__main__":
    main()
