"""Draft a text file with Gemini from instructions plus project files given as context.

Usage: python tools/gemini_draft.py <out_file> "<instructions>"|@instructions.txt context1 [context2 ...]
Reads GEMINI_API_KEY from ../.env. Sends only the instructions and the listed files.
Used during the hackathon to draft long prose (README, docs); every draft is checked by hand before commit.
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MODEL = os.environ.get("DRAFT_MODEL", "gemini-4-hydrogen")


def load_env():
    for line in (REPO / ".env").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    load_env()
    out, task, files = Path(sys.argv[1]), sys.argv[2], sys.argv[3:]
    if task.startswith("@"):  # @path: read the instructions from a file (avoids shell quoting problems)
        task = Path(task[1:]).read_text(encoding="utf-8")
    context = "\n\n".join(f"===== FILE: {f} =====\n{Path(f).read_text(encoding='utf-8')}" for f in files)
    body = {"model": MODEL, "messages": [
        {"role": "system", "content": "You write precise technical documentation. Use only facts from the given files; "
                                      "never invent numbers, names, URLs or features. If a fact is missing, write TODO. "
                                      "Output only the requested file content, no preamble, no code fence around it."},
        {"role": "user", "content": f"{task}\n\n{context}"}]}
    request = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", json.dumps(body).encode(),
        {"Content-Type": "application/json", "Authorization": f"Bearer {os.environ['GEMINI_API_KEY']}"})
    with urllib.request.urlopen(request, timeout=300) as response:
        text = json.load(response)["choices"][0]["message"]["content"]
    out.write_text(text.strip() + "\n", encoding="utf-8")
    print(f"wrote {out} ({len(text)} chars)")


if __name__ == "__main__":
    main()
