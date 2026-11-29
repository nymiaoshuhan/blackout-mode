<p align="center">
  <img src="docs/media/banner.jpg" alt="Berlin, January 2026: no power, no network, up to 5 days. Your roommate collapses. You don't speak German." width="100%">
</p>

<h1 align="center">Blackout Mode</h1>

<h3 align="center">Your phone still gets you help when the network is down and you don't speak German.</h3>

<p align="center">
  <a href="#how-it-was-built"><img alt="distil labs · Going Offline" src="https://img.shields.io/badge/distil%20labs-Going%20Offline-1c2530?style=flat-square"></a>
  <a href="#results"><img alt="0.904, teacher 0.891" src="https://img.shields.io/badge/Qwen3.5--2B-0.904%20(teacher%200.891)-2f9e6b?style=flat-square"></a>
  <a href="#results"><img alt="Untrained 0.383" src="https://img.shields.io/badge/untrained-0.383-5b6172?style=flat-square"></a>
  <a href="https://huggingface.co/miaoshuhan/blackout-mode-qwen3.5-2b-gguf"><img alt="GGUF on Hugging Face" src="https://img.shields.io/badge/GGUF%201.2%20GB-Hugging%20Face-f5a524?style=flat-square&logo=huggingface&logoColor=white"></a>
  <a href="MODEL.md#phones-measured-without-a-gpu-estimated-on-phones"><img alt="No GPU: 2 GB, 4.7 s per SOS" src="https://img.shields.io/badge/no%20GPU-2%20GB%20%C2%B7%204.7%20s%20per%20SOS-1c2530?style=flat-square"></a>
  <a href="#how-we-checked-it"><img alt="0 bytes to the internet" src="https://img.shields.io/badge/sent%20to%20the%20internet-0%20bytes-2f9e6b?style=flat-square"></a>
  <a href="#partners"><img alt="Gradium listens and talks back" src="https://img.shields.io/badge/Gradium-listens%20%26%20talks%20back-1c2530?style=flat-square"></a>
</p>

<p align="center"><a href="https://youtu.be/za26ghMEJM0"><strong>▶ Watch the 2-minute demo video</strong></a></p>

<p align="center">
  <a href="#what-it-does"><strong>What it does</strong></a> ·
  <a href="#which-part-runs-where">Architecture</a> ·
  <a href="#how-we-checked-it"><strong>How we checked it</strong></a> ·
  <a href="#results">Results</a> ·
  <a href="#partners"><strong>Partners</strong></a> ·
  <a href="#setup">Run it</a> ·
  <a href="MODEL.md">Model card</a> ·
  <a href="#limits">Limits</a>
</p>

---

You're an international student in a Berlin dorm. The power is out, the network is down, and your roommate has just collapsed. You don't speak German. You type one message in English, and your phone, with no internet, turns it into actions: an SOS to 112 with your location, then the German phrases to read out when the call connects.

**Blackout Mode** is an offline emergency helper for people in Germany who don't speak German. You write what happened in your own words, in English or German. A small model on the phone turns that into actions: an SOS to 112 with your location, the flashlight strobe, a check-in timer, a first-aid card, and the German sentences to read out on the call. It needs no internet, no account and no special hardware: any phone with about **2 GB of free memory**, plus a Germany pack downloaded beforehand. Without a GPU, a full SOS takes about **4.7 s** ([measurement and phone estimates](MODEL.md#phones-measured-without-a-gpu-estimated-on-phones)).

We built it in 30 hours at the Big Berlin Hack 2026 for the distil labs "Going Offline" track. The model is **Qwen3.5-2B**, fine-tuned into a **1.2 GB** file that answers only with phone tool calls.

![Same message on three phones: by hand, untrained 2B, fine-tuned 2B, with a scorecard](docs/media/compare.webp)

The model decides **what to do**. A **Germany pack**, installed beforehand like an offline language pack, holds the fixed text: checked German 112 phrases with pronunciation and offline audio, and BBK / German Red Cross guide cards with the official German text. **The model never writes German.**

## Which part runs where

| Part | Runs on | What it does | Needs a network? |
| --- | --- | --- | --- |
| **Blackout Mode model** | The phone (demo: a laptop) via llama.cpp | Turns one message into tool calls: SOS, location, call, SOS light, battery saver, check-in timer, guide card | **No** |
| **Germany pack** | Shipped with the app | Checked German 112 phrases with pronunciation, 38 recordings that play offline, 9 official guide cards | **No** |
| **Release gate** | Build time | Every new model version must pass the same checks before it ships | Build time only |
| **🎤 Voice input** | Gradium speech-to-text | Speak instead of type; the transcript lands in the text box to check | Only when a link exists (button hides offline) |

<p align="center">
  <img src="docs/media/architecture.png" alt="Architecture: on the phone, offline, a message goes to the Blackout Mode model, which emits tool calls for phone actions and picks texts from the Germany pack. Only with a link: Gradium voice input, and delivery of the queued SOS to 112 and family. Packed before the blackout: distil labs training, Gradium recordings, Gemini baseline and audits, Aikido scan." width="100%">
</p>

## Why

- **Berlin, January 2026:** Arson on the power grid left about 50,000 households without power for up to 5 days, and mobile and fixed networks went down with the power.
- **Berlin, September 2025:** Arson in Johannisthal cut power for just under 50,000 customers for about 60 hours.
- **Ahr valley, July 2021:** Flooding knocked about 130 Telekom mobile sites offline and overloaded the Koblenz control centre, leaving callers to 112 unable to get through.
- **Cell-site backup limits:** German cell-site batteries usually last about 30 minutes, and there is no general legal duty to protect cell sites with backup power for a set duration.

See [SOURCES.md](SOURCES.md) for the full list of official reports and news references.

## What it does

A user types one message in English or German. With a connection, they can also speak it: the 🎤 button sends the recording to Gradium speech-to-text and puts the transcript in the text box to check before sending. Typing always works offline. The model turns that message into tool calls in a single turn and never generates free-form advice.

The 7 tools defined in [blackout-mode/job_description.json](blackout-mode/job_description.json) are:

1. `send_sms(to, message)` — Sends a text message of at most 160 characters to `112` or a named contact.
2. `share_location(to)` — Sends the phone's current GPS position to `112`, `family`, or a named contact.
3. `call(to)` — Starts a phone call to `112` or a named contact.
4. `flashlight_sos(on)` — Turns the flashlight SOS strobe on or off so rescuers can see the phone.
5. `low_power_mode(on)` — Turns battery saving on or off.
6. `set_checkin_timer(minutes, notify)` — Prompts the user to confirm they are OK every `minutes` and alerts a contact if missed.
7. `show_guide(topic)` — Displays a pre-written offline guidance card (`flood`, `fire`, `earthquake`, `storm`, `power_outage`, `gas_leak`, `bleeding`, `cpr`, `shelters`).

Guide cards use official BBK / German Red Cross (DRK) text and are never written by the model. Because SMS to 112 is not a standard channel in Germany (only available to registered users through the internet-dependent nora app), a generated 112 SOS message acts as a script for calling 112 (covering the five W's).

## Demo

The local web app in `app/` serves a phone mock-up with three comparison modes:

- **Fine-tuned:** Runs the distil-trained Qwen3.5-2B model on port 8080.
- **Untrained:** Runs the untrained Qwen3.5-2B base model on port 8081.
- **All three · same message:** Displays three lanes side by side for the same input:
  1. By hand (a labelled illustration).
  2. Untrained 2B (live).
  3. Fine-tuned 2B (live).

![Wi-Fi off: one message, an SOS with location, then the German 112 phrases](docs/media/demo.webp)

For the built-in demo chips, the UI grades each predicted action against the expected tool calls and runs an invented-number check. The live session panel monitors `/api/info` and confirms `0 bytes` sent to the internet.

## How we checked it

Every number in this repository can be traced to a file, and no model version shipped on a hunch.

| Check | What it showed | Evidence |
|---|---|---|
| **Test set frozen before training** | 182 held-out messages, set aside before any training; one judge scores every model | [eval/](eval/) |
| **Fine-tuned vs untrained vs cloud** | Untrained 0.383 → fine-tuned **0.904**, level with its GLM-5.3 teacher (0.891), ahead of Gemini 3.8 Flash (0.835) | [Results](#results) |
| **Rule-based exact check** (no LLM judge) | 170/182 exact tool calls, **0 missed SOS, 0 false SOS** | [eval/check_local.py](eval/check_local.py) |
| **Release gate for every new version** | Judge ≥ 0.88, all 7 demo messages correct on 3 of 3 runs, real-message test; versions that fell short were not shipped | [MODEL.md](MODEL.md#iterations) |
| **30 real disaster texts**, never trained on | Labels drafted by Gemini 4 Hydrogen, then **reviewed by a person** (no label changed); the shipped model caught **2 of 2** life-threatening messages | [MODEL.md](MODEL.md#real-messages-real30) |
| **Independent data audits** | Gemini 4 Hydrogen audited the test labels (172 of 182 follow the rules) and the facts in every generated SOS | [MODEL.md](MODEL.md#audits-by-gemini-4-hydrogen) |
| **Without a GPU** | 2.06 GB RAM, 20 tokens/s, full SOS answer in 4.7 s on a laptop CPU | [MODEL.md](MODEL.md#phones-measured-without-a-gpu-estimated-on-phones) |
| **Security scan** | Aikido: 9 issues found, 5 fixed, 3 not applicable | [Security](#security) |
| **Every real-world claim sourced** | Outage figures, battery limits, official guide-card texts with their URLs | [SOURCES.md](SOURCES.md), [app/static/guides.json](app/static/guides.json) |

## Results

![Accuracy on 182 held-out messages: the 1.2 GB fine-tuned model keeps up with the cloud](docs/media/chart.webp)

All judge scores below are evaluated on the same 182 held-out messages (230 scored assistant turns) using `zai.glm-5.3-low-thinking` as the judge ([charts/scores.csv](charts/scores.csv)):

| Model | Runs | Judge score |
|---|---|---|
| Qwen3-0.6B, base | untrained | 0.270 |
| Qwen3.5-2B, base | untrained | 0.383 |
| GPT-6.2 Sol | cloud API | 0.600 |
| Qwen3-0.6B, fine-tuned | on laptop | 0.787 |
| Gemini 3.8 Flash | cloud API | 0.835 |
| GLM-5.3 (teacher) | cloud API | 0.891 |
| **Qwen3.5-2B, fine-tuned** | **1.2 GB, on laptop, offline** | **0.904** |

**Why not a smaller model?** The fine-tuned Qwen3-0.6B reached 0.787 and missed one real SOS; the 2B missed none and still fits a phone (about 2 GB of RAM). Details: [MODEL.md](MODEL.md#why-the-2b-not-a-smaller-model).

To check these numbers, see [eval/](eval/). It holds the 182 test rows, the exact prompt and judge settings, every model's judged answers per row, and `score_predictions.py`, which recomputes each judge score above. The two untrained scores (0.383, 0.270) come from the distil labs training reports, where the platform evaluates the base model; no per-row file exists for them.

Rule-based exact first-turn tool-call check ([eval/check_local.py](eval/check_local.py)) on the same 182 held-out messages:

| Model | Exact match | Missed SOS | False SOS | Median latency |
|---|---|---|---|---|
| Qwen3.5-2B fine-tuned, Q4_K_M on llama.cpp (laptop GPU) | 170/182 (0.934) | 0 | 0 | ~1 s |
| Gemini 4 Hydrogen (cloud API) | 169/182 (0.929) | 0 | 0 | 2.5 s |
| Gemini 4 Neon (cloud API) | 162/182 (0.890) | 1 | 0 | 5.9 s |

**Iteration 2 rollback:** Iteration 2 added 481 training rows (1,494 total) aimed at reducing invented facts and head counts in SMS. An audit of 81 first-turn SMS showed invented facts fell from 28 to 18 and invented head counts fell from 2 to 0, but wrong or missing tool calls rose from 4 to 7 and recipient mismatches rose from 8 to 11. The judge score dropped from 0.904 to 0.857, so Iteration 2 was rolled back and Iteration 1 (1,013 rows) was kept. See [MODEL.md](MODEL.md) for full evaluation details.

**Stress test on real messages (labels drafted by Gemini, reviewed by a person):** Tested on 30 real disaster SMS from Disaster Response Messages with personal data removed. These messages were used for testing only, never trained on, and the raw data is not in this repo. The model caught 2 of 2 life-threatening messages and produced 5 false alarms on the remaining 28. The cause is that the training set has no rows that require zero actions. Iteration 3 added them and cut false alarms to 1, but missed one real SOS; iteration 4 caught it but then sent an SOS for a gas smell. Neither passed every gate check, so the release stays on iteration 1 (details in [MODEL.md](MODEL.md#iterations)).

## How it was built

1. **Seeds:** 20 examples written by hand by the team.
2. **Teacher generation:** `zai.glm-5.3-low-thinking` generated synthetic user messages and tool-call answers across three mutators (`situation`, `request`, `language`) defined in [blackout-mode/config.yaml](blackout-mode/config.yaml).
3. **Validator:** A second LLM pass checked each generated row against the task rules and rejected rule violations (about 90% passed).
4. **Datasets:** 1,013 training rows (20 seed + 993 generated) and 182 frozen held-out test rows (20 hand-written + 162 generated).
5. **LoRA fine-tuning:** Qwen3.5-2B trained for 3 epochs (LoRA rank 64, effective batch size 16, learning rate 2e-4) on the distil labs platform.
6. **Quantization and serving:** Merged adapter converted to GGUF Q4_K_M (`blackout-2b-q4km.gguf`, 1.2 GB) and served locally via `llama.cpp`.

## Setup

### Prerequisites

- Python 3
- `llama.cpp` build `b11669` (`llama-server`, `llama-quantize`, and source checkout for `convert_hf_to_gguf.py` if rebuilding)
- Node.js and npm (only required for rendering or previewing the Remotion video)
- On WSL with prebuilt CUDA binaries, add the directory containing `libcudart.so.12` and `libcublas.so.12` to `LD_LIBRARY_PATH` so `llama-server` does not fall back to CPU.

### Get or rebuild the GGUF

- **Prebuilt GGUF (recommended):** download `blackout-2b-q4km.gguf` (1.27 GB) from Hugging Face: <https://huggingface.co/miaoshuhan/blackout-mode-qwen3.5-2b-gguf>, for example `huggingface-cli download miaoshuhan/blackout-mode-qwen3.5-2b-gguf blackout-2b-q4km.gguf --local-dir local`.
- **Rebuild from distil labs.** These commands run in a checkout of the distil labs hackathon starter repo, which provides `examples/tools/merge.py`, next to a llama.cpp source checkout (`llama.cpp-src`). Neither is part of this repo.

```bash
distil slm download --destination local/model <slm-id> && tar -xf local/model/model.tar -C local/model
python3 -m venv .venv && .venv/bin/pip install torch transformers peft accelerate openai ./llama.cpp-src/gguf-py
.venv/bin/python examples/tools/merge.py local/model local/merged
.venv/bin/python llama.cpp-src/convert_hf_to_gguf.py local/merged --outfile local/blackout-2b-f16.gguf --outtype f16
llama-quantize local/blackout-2b-f16.gguf local/blackout-2b-q4km.gguf Q4_K_M
```

### Start the model servers

Start the fine-tuned model on port 8080:

```bash
llama-server -m local/blackout-2b-q4km.gguf --jinja -ngl 99 -c 8192 --port 8080 --reasoning off
```

To use the side-by-side comparison mode, start the untrained base Qwen3.5-2B GGUF on port 8081:

```bash
llama-server -m <path-to-untrained-base.gguf> --jinja -ngl 99 -c 8192 --port 8081 --reasoning off
```

### Configure and run the demo app

Copy `.env.example` to `.env` if you plan to run the optional helper tools. The demo app itself needs no API keys; only the optional 🎤 voice input reads `GRADIUM_API_KEY` (without it, the button shows a message and typing works as usual):

```bash
cp .env.example .env
```

Start the Python server and open `http://127.0.0.1:8000` (use `127.0.0.1` rather than `localhost` on Windows to avoid IPv6 lookup delays):

```bash
python app/server.py
```

Environment variables supported by `app/server.py`:
- `LOCAL_MODEL_URL` (default `http://127.0.0.1:8080/v1`)
- `BASE_MODEL_URL` (default `http://127.0.0.1:8081/v1`)
- `HOST` (default `127.0.0.1`)
- `PORT` (default `8000`)

### Video

```bash
cd video
npm install
npm run studio   # opens Remotion Studio on port 8123
npm run render   # renders out/blackout-mode.mp4
```

## APIs, frameworks and tools used

| Name | What for | Where in the repo | In offline core path? |
|---|---|---|---|
| distil labs | Synthetic data generation, LoRA training, judge evaluation | `blackout-mode/` | Training only; the model it produced is the core |
| Qwen3.5-2B | Base student model fine-tuned to 1.2 GB GGUF | `blackout-mode/config.yaml`, `MODEL.md` | Yes |
| GLM-5.3 (`zai.glm-5.3-low-thinking`) | Teacher model and LLM judge | `blackout-mode/config.yaml`, `MODEL.md` | No |
| llama.cpp | Local inference (`llama-server`) and GGUF quantization | `app/server.py`, `MODEL.md` | Yes |
| Python standard library server | HTTP server and UI API (`http.server`, `urllib`) | `app/server.py` | Yes |
| Gemini API | Comparison model, label drafting, frame and video review, doc drafting | `tools/gemini_review.py`, `tools/gemini_video_review.py`, `tools/gemini_draft.py`, `MODEL.md` | No |
| F13 | Illustration asset generation | `tools/f13_assets.py`, `.env.example` | No |
| Gradium | German 112 phrases recorded for the Germany pack (played offline); optional voice input (speech-to-text, online only); video voiceover | `tools/pack_audio.py`, `app/static/pack_audio/`, `app/server.py` (`/api/asr`), `tools/voiceover.py` | The recordings ship with the app and play offline. Voice input is the only feature that uses the internet; it is hidden offline and every byte it sends is counted in the app |
| Remotion | 2-minute demo video | `video/` | No |
| Hugging Face | Hosts the prebuilt GGUF (1.27 GB) so anyone can run the demo without a distil labs account | [miaoshuhan/blackout-mode-qwen3.5-2b-gguf](https://huggingface.co/miaoshuhan/blackout-mode-qwen3.5-2b-gguf) | Download once, then offline |
| Aikido | Security scan of this repository | [Security](#security), `docs/security/` | No |
| BBK and DRK texts | Official offline guidance cards | `app/` | Yes |
| Disaster Response Messages | Preliminary stress test on 30 real SMS (excluded from repo) | Excluded via `.gitignore` | No |

## Partners

| Partner | Where it runs | Key contribution | Without it |
| --- | --- | --- | --- |
| **distil labs** | Build time, then offline on the device | Turned 20 hand-written seeds into 993 validated training rows with a GLM-5.3 teacher, fine-tuned Qwen3.5-2B with LoRA, and scored it: **0.383 → 0.904**, above its teacher (0.891) | No small model that does the job offline |
| **Gradium** | Build time (offline audio) + the app (voice input, online only) | **Talks back:** 38 German 112 phrases recorded once and shipped with the app, so "Hear it in German" works with no network. **Listens:** 🎤 speech-to-text (English and German) when a link exists. Also the video narration | Phrases only as text, read by a student who doesn't speak German |
| **Google DeepMind · Gemini** | Build time and review | Cloud baseline on the same 182 rows (Gemini 3.8 Flash 0.835; Gemini 4 Hydrogen and Neon on the rule check), audits of test labels and SMS facts, drafted the real-message labels, watched every video render | No independent check of our data and claims |
| **Aikido** | Build time | Scanned the repository: 9 issues found, 5 fixed, 3 not applicable (see [Security](#security)) | Unreviewed attack surface in the demo server |
| **F13** | Build time | Vector illustrations for the app and video (`tools/f13_assets.py`) | Placeholder art |

## Security

Aikido scanned the repository on Saturday evening. First scan, before any fixes:

![Aikido first scan: 9 grouped issues, 1 high, 5 medium, 3 low](docs/security/aikido-before.png)

What we changed, and what we judged not applicable:

| Finding | Verdict | What we did |
|---|---|---|
| Uncontrolled resource consumption (`app/server.py`) | Real | The request body is capped at 16 KB (413 above that). |
| Missing authentication (`app/server.py`) | Real for a local server | The server listens on 127.0.0.1 only. It now accepts only `127.0.0.1`/`localhost` Host headers (stops DNS rebinding), only `application/json` bodies, and only its own Origin. Other websites open in the same browser can no longer call the model. |
| Information exposure through sent data (`app/server.py`) | Real | Error responses no longer include exception text or the model server's reply; details go to the server terminal only. |
| XSS / document write (`app/index.html`, `tools/f13_assets.py`) | Partly real | Model output was already escaped. Now `'` is escaped too, tool names and guide topics are looked up as own properties only, timings are forced to numbers, and every response carries a Content-Security-Policy: the page can only talk to its own server, and static SVG/JSON files are sandboxed. `tools/f13_assets.py` already rejected generated SVGs containing scripts or external references. |
| Exposure of sensitive information (`app/index.html`) | Real, minor | External guide links open with `rel="noopener noreferrer"`. |
| Remote code execution (`app/server.py`) | Not applicable | `subprocess` runs only `nvidia-smi` with a fixed argument list, no shell and no user input. |
| SSRF (`app/server.py`, `tools/f13_assets.py`) | Not applicable | Request URLs come from environment variables set by whoever runs the tool; the backend name from the page is checked against a fixed list. |
| GitHub organization IP allow list | Not applicable | Personal account, not an organization. |

The checks we ran after the fixes (normal use works; foreign Host, foreign Origin, non-JSON body, oversized body, non-object JSON and path traversal are all refused) are listed in the commit that made the changes.

## Repository layout

- `app/` — Local Python demo server (`server.py`) and phone web UI.
- `blackout-mode/` — Task prompt, 7 tool schemas (`job_description.json`), and distil labs training config (`config.yaml`).
- `charts/` — Evaluation scores (`scores.csv`).
- `eval/` — Held-out test set, per-row predictions of every model, and the scripts that recompute the scores.
- `tools/` — Helper scripts: F13 asset generation (`f13_assets.py`), Gemini jury-style frame review (`gemini_review.py`) and Gemini doc drafting (`gemini_draft.py`).
- `video/` — Remotion project for the 2-minute demo video.
- `SOURCES.md` — Official sources for power-outage and mobile-network claims.
- `MODEL.md` — Model card, dataset breakdown, training hyperparameters, evaluations, and limits.

## Limits

- **Synthetic training data:** Training rows are synthetic (generated by the teacher model from 20 hand-written seeds), not real emergency transcripts.
- **Recipient naming:** When a message gives both a relationship and a name ("my wife Sarah"), the model outputs `wife Sarah`, `wife`, or `Sarah` inconsistently.
- **Invented details in SOS text:** An SOS sometimes adds a head count or detail not stated in the input (13 of 24 first-turn SOS texts flagged in audit).
- **Decision only, no OS execution:** Phone operating systems restrict what apps can trigger automatically. iOS requires user confirmation to send an SMS or place a call, and neither iOS nor Android lets an app enable battery saving directly.
- **112 SMS in Germany:** SMS to 112 does not reach dispatchers in Germany except for registered users of the internet-dependent nora app. The 112 SOS text is used as a script for calling 112.
- **Languages:** Supports English and German only; SMS texts match the input language.
- **Guide card content and licensing:** Guide cards are not stored in the model weights; the model only picks the topic. DRK guide cards require permission before any public release.
- **Not a medical or emergency-service product:** Built as a hackathon prototype; benchmark scores on 182 rows carry noise of a few points.

## License

Code: [MIT](LICENSE). Not covered by it: the model weights follow the Qwen3.5-2B base model's license; BBK guide-card texts are quoted word for word with credit under BBK's terms; German Red Cross (DRK) texts need DRK's permission before any public release; real disaster messages are not included.
