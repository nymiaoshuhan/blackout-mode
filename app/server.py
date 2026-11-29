"""Blackout Mode demo server.

Serves the phone mock-up and turns one user message into tool calls by asking a local,
OpenAI-compatible llama-server with the system prompt and tools from the training dataset.
Everything runs on the device; nothing goes to the internet. The one exception is the optional, labelled
voice input (/api/asr): with a connection, a recording goes to Gradium speech-to-text, and every byte sent
is counted in /api/info as bytes_to_internet.
  local -> the distil-trained model
  base  -> the untrained base model (for the before/after comparison)

Run: python app/server.py   then open http://localhost:8000
Env: LOCAL_MODEL_URL (default http://127.0.0.1:8080/v1), BASE_MODEL_URL (default http://127.0.0.1:8081/v1),
     HOST (default 127.0.0.1), PORT (default 8000).
Use 127.0.0.1, not localhost: on Windows "localhost" tries IPv6 first and adds about 2 s per request.
"""
import json
import os
import socket
import subprocess  # only runs nvidia-smi with a fixed argument list, never with user input
import sys
import threading
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
STATIC = ROOT / "static"
TYPES = {".svg": "image/svg+xml", ".png": "image/png", ".css": "text/css", ".js": "text/javascript",
         ".json": "application/json; charset=utf-8", ".wav": "audio/wav"}


def load_env(path):
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())


load_env(REPO / ".env")
JOB = json.loads((REPO / "blackout-mode" / "job_description.json").read_text(encoding="utf-8"))

BACKENDS = {
    "local": {"url": os.environ.get("LOCAL_MODEL_URL", "http://127.0.0.1:8080/v1"), "model": "local", "key": None,
              "label": "Fine-tuned Qwen3.5-2B · on device"},
    "base": {"url": os.environ.get("BASE_MODEL_URL", "http://127.0.0.1:8081/v1"), "model": "base", "key": None,
             "label": "Untrained Qwen3.5-2B · on device"},
}
SESSION = {"requests": 0, "actions": 0, "bytes_to_internet": 0, "started": time.time()}
SESSION_LOCK = threading.Lock()

# Voice input only: the model never needs the internet. English and German, as the model takes both.
ASR_URL = "https://api.gradium.ai/api/speech/asr?json_config=" + urllib.parse.quote(json.dumps({"language": "en,de"}))
MAX_AUDIO = 4 * 1024 * 1024  # about 40 s of 48 kHz 16-bit mono WAV


def transcribe(audio):
    """Send one WAV recording to Gradium speech-to-text and return the transcript. Counts the bytes sent."""
    key = os.environ.get("GRADIUM_API_KEY")
    if not key:
        raise RuntimeError("GRADIUM_API_KEY missing")
    req = urllib.request.Request(ASR_URL, data=audio, method="POST",
                                 headers={"x-api-key": key, "Content-Type": "audio/wav"})
    with SESSION_LOCK:
        SESSION["bytes_to_internet"] += len(audio)
    words = []
    with urllib.request.urlopen(req, timeout=30) as response:  # one JSON event per line
        for line in response:
            if line.strip():
                event = json.loads(line)
                if event.get("type") == "text":
                    words.append(str(event.get("text", "")))
    return " ".join(w for w in words if w).strip()


def get_json(url, timeout=2):
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return json.load(response)


def internet_reachable():
    """True if this laptop could reach the internet right now. The app never uses it; this only proves it."""
    try:
        socket.create_connection(("1.1.1.1", 443), timeout=0.8).close()
        return True
    except OSError:
        return False


def gpu_status():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.used,memory.total,utilization.gpu",
                              "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=3).stdout
        name, used, total, util = [v.strip() for v in out.splitlines()[0].split(",")]
        return {"name": name, "mem_used_mb": int(used), "mem_total_mb": int(total), "util": int(util)}
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        return None


RUNTIME_CACHE = {}


def runtime_info(name):
    """What llama-server reports about the model it is serving, read live.

    A status query that lands while the model is generating can be slow; a recent good answer is
    reused for 15 s so one slow poll does not show "not running" during a live demo."""
    info = read_runtime(name)
    if info["up"]:
        RUNTIME_CACHE[name] = (time.time(), info)
    elif name in RUNTIME_CACHE and time.time() - RUNTIME_CACHE[name][0] < 15:
        return RUNTIME_CACHE[name][1]
    return info


def read_runtime(name):
    base = BACKENDS[name]["url"]
    try:
        meta = get_json(base + "/models", timeout=5)["data"][0]
        info = {"up": True, "file": meta.get("id"), "address": base.rsplit("/v1", 1)[0].split("//", 1)[-1]}
        m = meta.get("meta") or {}
        info.update(params=m.get("n_params"), bytes=m.get("size"), ctx=m.get("n_ctx"))
        try:
            props = get_json(base.rsplit("/v1", 1)[0] + "/props", timeout=5)
            info.update(quant=props.get("model_ftype"), build=props.get("build_info"))
        except (OSError, ValueError):
            pass
        return info
    except (OSError, ValueError, KeyError, IndexError):
        return {"up": False}
UNREACHABLE = {
    "local": "The on-device model is not running. Start llama-server on port 8080.",
    "base": "The base model is not running. Start a second llama-server with the untrained model on port 8081.",
}


def act(text, name):
    backend = BACKENDS[name]
    body = {
        "model": backend["model"],
        "messages": [{"role": "system", "content": JOB["task_description"]},
                     {"role": "user", "content": text}],
        "tools": JOB["tools"],
        "temperature": 0,
        # A good answer is ~150 tokens. The untrained model can loop for minutes ("let me re-read the
        # instructions..."); cut it off so the page shows its failure instead of waiting for a timeout.
        "max_tokens": 400,
    }
    headers = {"Content-Type": "application/json"}
    if backend["key"]:
        headers["Authorization"] = f"Bearer {backend['key']}"
    request = urllib.request.Request(backend["url"] + "/chat/completions", json.dumps(body).encode(), headers)
    started = time.perf_counter()
    with urllib.request.urlopen(request, timeout=60) as response:
        reply = json.load(response)
    message = (reply.get("choices") or [{}])[0].get("message") or {}
    calls, skipped = [], 0
    for call in message.get("tool_calls") or []:
        # Parse each call on its own: one malformed call must not drop the valid ones.
        try:
            fn = call["function"]
            args = fn.get("arguments") or {}
            calls.append({"name": fn["name"], "arguments": json.loads(args) if isinstance(args, str) else args})
        except (KeyError, TypeError, ValueError):
            skipped += 1
    with SESSION_LOCK:
        SESSION["requests"] += 1
        SESSION["actions"] += len(calls)
    t = reply.get("timings") or {}
    return {"calls": calls, "skipped": skipped, "text": message.get("content"), "backend": name,
            "label": backend["label"], "ms": round((time.perf_counter() - started) * 1000),
            "timings": {"prompt_tokens": t.get("prompt_n"), "cached_tokens": t.get("cache_n"),
                        "generated_tokens": t.get("predicted_n"), "tokens_per_s": t.get("predicted_per_second"),
                        "server_ms": round((t.get("prompt_ms") or 0) + (t.get("predicted_ms") or 0))}}


MAX_BODY = 16 * 1024  # one message is at most 2,000 characters; anything bigger is not a real request
# The page may only talk to this server: no external scripts, styles, images or requests.
CSP_PAGE = ("default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self'; "
            "connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
# Static files (SVG drawings, JSON) never run scripts, even when opened directly.
CSP_STATIC = "default-src 'none'; style-src 'unsafe-inline'; img-src data:; sandbox"


class Handler(BaseHTTPRequestHandler):
    allowed_hosts = set()  # filled in at startup from HOST and PORT
    allowed_origins = set()

    def _send(self, status, payload, content_type="application/json"):
        data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Security-Policy", CSP_PAGE if content_type.startswith("text/html") else CSP_STATIC)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(data)

    def _host_ok(self):
        # Blocks DNS rebinding: a foreign website that points its own name at 127.0.0.1 sends its own Host header.
        if self.headers.get("Host", "") in self.allowed_hosts:
            return True
        self._send(421, {"error": "unknown host"})
        return False

    def do_GET(self):
        if not self._host_ok():
            return
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            return self._send(200, (ROOT / "index.html").read_bytes(), "text/html; charset=utf-8")
        if path == "/api/info":
            name = self.path.partition("backend=")[2] or "local"
            return self._send(200, {"runtime": runtime_info(name if name in BACKENDS else "local"),
                                    "gpu": gpu_status(), "internet": internet_reachable(),
                                    "session": dict(SESSION), "bytes_to_internet": SESSION["bytes_to_internet"]})
        if path.startswith("/static/"):
            file = (STATIC / path[len("/static/"):]).resolve()
            if file.is_file() and STATIC.resolve() in file.parents and file.suffix in TYPES:
                return self._send(200, file.read_bytes(), TYPES[file.suffix])
        self._send(404, {"error": "not found"})

    def do_POST(self):
        if not self._host_ok():
            return
        if self.path not in ("/api/act", "/api/asr"):
            return self._send(404, {"error": "not found"})
        # Only this page may ask the model: other websites in the same browser cannot send JSON here without a
        # CORS preflight, which this server never answers, and a browser always sends their Origin.
        origin = self.headers.get("Origin")
        if origin is not None and origin not in self.allowed_origins:
            return self._send(403, {"error": "forbidden origin"})
        if self.path == "/api/asr":
            return self._asr()
        if self.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
            return self._send(415, {"error": "send application/json"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 <= length <= MAX_BODY:
                return self._send(413, {"error": "request too large"})
            payload = json.loads(self.rfile.read(length) or b"{}")
            if not isinstance(payload, dict):
                raise ValueError("not an object")
            text = str(payload.get("text", "")).strip()[:2000]
            name = payload.get("backend", "local")
        except ValueError:
            return self._send(400, {"error": "invalid JSON"})
        if not text or name not in BACKENDS:
            return self._send(400, {"error": "need text and backend local|base"})
        try:
            self._send(200, act(text, name))
        # Details go to this terminal only; the page gets a short message without internals.
        except urllib.error.HTTPError as err:
            print(f"{name} model returned {err.code}: {err.read().decode(errors='replace')[:300]}", file=sys.stderr)
            if err.code == 500:
                # llama-server answers 500 when the model wrote a tool call it cannot parse. That is the
                # model failing, not the demo: show it as an answer with no usable action.
                with SESSION_LOCK:
                    SESSION["requests"] += 1
                return self._send(200, {"calls": [], "skipped": 1, "broken": True, "text": None, "backend": name,
                                        "label": BACKENDS[name]["label"], "ms": 0, "timings": {}})
            self._send(502, {"error": f"model returned {err.code}"})
        except (socket.timeout, TimeoutError):
            self._send(504, {"error": "The model took longer than 60 s and was stopped."})
        except (urllib.error.URLError, ConnectionError) as err:
            if isinstance(getattr(err, "reason", None), (socket.timeout, TimeoutError)):
                return self._send(504, {"error": "The model took longer than 60 s and was stopped."})
            self._send(503, {"error": UNREACHABLE[name]})
        except Exception:  # never leave the page without an answer during a live demo
            traceback.print_exc()
            self._send(500, {"error": "unexpected error, see the server terminal"})

    def _asr(self):
        # audio/wav is not a CORS-safelisted type, so other websites need a preflight this server never answers.
        if self.headers.get("Content-Type", "").split(";")[0].strip() != "audio/wav":
            return self._send(415, {"error": "send audio/wav"})
        try:
            length = int(self.headers.get("Content-Length", 0))
        except ValueError:
            return self._send(400, {"error": "bad Content-Length"})
        if not 0 < length <= MAX_AUDIO:
            return self._send(413, {"error": "Recording too long: keep it under about 40 s."})
        audio = self.rfile.read(length)
        try:
            self._send(200, {"text": transcribe(audio)})
        except RuntimeError:
            self._send(503, {"error": "Voice input is not set up (no Gradium key). Type your message instead."})
        except urllib.error.HTTPError as err:
            print(f"Gradium ASR returned {err.code}: {err.read().decode(errors='replace')[:300]}", file=sys.stderr)
            self._send(502, {"error": f"Speech-to-text returned {err.code}. Type your message instead."})
        except (urllib.error.URLError, ConnectionError, TimeoutError, socket.timeout):
            self._send(503, {"error": "Voice input needs internet. Type your message instead: that works offline."})
        except Exception:
            traceback.print_exc()
            self._send(500, {"error": "unexpected error, see the server terminal"})

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    host, port = os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", 8000))
    names = {"127.0.0.1", "localhost", host}
    Handler.allowed_hosts = {f"{n}:{port}" for n in names}
    Handler.allowed_origins = {f"http://{n}:{port}" for n in names}
    print(f"Blackout Mode demo on http://{'localhost' if host == '127.0.0.1' else host}:{port}")
    ThreadingHTTPServer((host, port), Handler).serve_forever()
