"""Run the test set's first user turns through the local model and compare tool calls.
Env BASE_URL / MODEL / API_KEY / MAX_TOKENS / DUMP (write the predictions as jsonl) point it at another OpenAI-compatible model (default: llama-server on :8080).
Match = same tools, same count, same non-message args (case-insensitive), order ignored; SOS = send_sms to 112."""
import json, os, sys, time
from openai import OpenAI
jd = json.load(open(sys.argv[1])); rows = [json.loads(l) for l in open(sys.argv[2])]
c = OpenAI(base_url=os.environ.get("BASE_URL", "http://127.0.0.1:8080/v1"), api_key=os.environ.get("API_KEY", "x"))
MODEL = os.environ.get("MODEL", "local")
def key(calls):
    out = []
    for f in calls:
        a = f["arguments"] if isinstance(f["arguments"], dict) else json.loads(f["arguments"])
        out.append((f["name"], tuple(sorted((k, str(v).lower()) for k, v in a.items() if k != "message"))))
    return sorted(out)
sos = lambda calls: any(f["name"] == "send_sms" and str((f["arguments"] if isinstance(f["arguments"], dict) else json.loads(f["arguments"])).get("to")) == "112" for f in calls)
hit = miss = false = text = 0; times = []; bad = []
dump = open(os.environ["DUMP"], "w") if os.environ.get("DUMP") else None  # one {"user","calls"} line per row
for r in rows:
    ms = [m for m in r["messages"] if m["role"] != "system"]
    ref = [t["function"] for t in ms[1].get("tool_calls") or []]
    t = time.time()
    m = c.chat.completions.create(model=MODEL, temperature=0, max_tokens=int(os.environ.get("MAX_TOKENS", 400)), tools=jd["tools"],
        messages=[{"role": "system", "content": jd["task_description"]}, {"role": "user", "content": ms[0]["content"]}]).choices[0].message
    times.append(time.time() - t)
    pred = [{"name": tc.function.name, "arguments": tc.function.arguments} for tc in (m.tool_calls or [])]
    text += not pred
    if dump: dump.write(json.dumps({"user": ms[0]["content"], "calls": [{"name": p["name"], "arguments": p["arguments"] if isinstance(p["arguments"], dict) else json.loads(p["arguments"])} for p in pred]}, ensure_ascii=False) + "\n")
    ok = key(pred) == key(ref); hit += ok
    miss += sos(ref) and not sos(pred); false += sos(pred) and not sos(ref)
    if not ok: bad.append((ms[0]["content"][:100], key(ref), key(pred)))
n = len(rows)
print(f"first-turn tool calls match {hit}/{n} = {hit/n:.3f} | missed SOS {miss} | false SOS {false} | text-only answers {text} | median {sorted(times)[n//2]*1000:.0f} ms")
for b in bad[:int(sys.argv[3]) if len(sys.argv) > 3 else 8]: print("-", b[0], "\n   ref ", b[1], "\n   pred", b[2])
