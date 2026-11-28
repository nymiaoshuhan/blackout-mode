"""Gemini auditors for the Blackout Mode test set and model outputs.

  labels  : does each reference answer in test.jsonl follow the task rules?
  facts   : does each SMS a model wrote state only facts the user's message gives (head count included)?

Usage:
  python gemini_audit.py labels <job_description.json> <test.jsonl> <out.jsonl>
  python gemini_audit.py facts  <job_description.json> <predictions.jsonl> <out.jsonl>
    (predictions.jsonl: lines with "user" and "calls", as written by check_local.py --dump)
Env: GEMINI_API_KEY; GEMINI_MODEL (default gemini-4-hydrogen).
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from openai import OpenAI

MODEL = os.environ.get("GEMINI_MODEL", "gemini-4-hydrogen")
client = OpenAI(base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
                api_key=os.environ["GEMINI_API_KEY"])

LABELS = """You audit labels for an emergency assistant. The assistant must follow these rules exactly:
<rules>
{rules}
</rules>
User message:
<message>{user}</message>
The reference answer (tool calls, all in the first turn):
<answer>{calls}</answer>
Work out the correct tool calls from the rules yourself, then compare. Ignore SMS wording and call order.
Return JSON: {{"verdict": "ok" | "wrong" | "ambiguous", "category": one of ["none","missing_call","extra_call","wrong_recipient","wrong_argument","sos_facts","rule_ambiguity"], "reason": "<one sentence>"}}"""

FACTS = """User message to an emergency assistant:
<message>{user}</message>
SMS texts the assistant wrote:
<sms>{sms}</sms>
Check every SMS against the message. The writer counts themself ("me and my 2 kids" = 3 people).
Return JSON: {{"head_count": "correct" | "wrong" | "invented" | "absent", "invented_facts": ["<each fact the message does not give>"], "missing_key_facts": ["<location or danger the message gives but the SOS leaves out>"]}}"""


def ask(prompt):
    for attempt in range(4):
        try:
            r = client.chat.completions.create(model=MODEL, temperature=0, response_format={"type": "json_object"},
                                               messages=[{"role": "user", "content": prompt}])
            return json.loads(r.choices[0].message.content)
        except Exception as err:  # rate limit or a malformed reply: retry, then record the failure
            last = str(err)
    return {"error": last[:200]}


def first_turn(row):
    ms = [m for m in row["messages"] if m["role"] != "system"]
    return ms[0]["content"], [t["function"] for t in ms[1].get("tool_calls") or []]


def main():
    mode, jd_path, data_path, out_path = sys.argv[1:5]
    rules = json.load(open(jd_path))["task_description"]
    rows = [json.loads(l) for l in open(data_path)]
    if mode == "labels":
        items = [first_turn(r) for r in rows]
        prompts = [LABELS.format(rules=rules, user=u, calls=json.dumps(c, ensure_ascii=False)) for u, c in items]
    else:
        items = [(r["user"], r["calls"]) for r in rows]
        sms = [[c["arguments"]["message"] for c in calls if c["name"] == "send_sms"] for _, calls in items]
        keep = [i for i, s in enumerate(sms) if s]
        items, prompts = [items[i] for i in keep], [FACTS.format(user=items[i][0], sms="\n".join(sms[i])) for i in keep]
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(ask, prompts))
    with open(out_path, "w") as f:
        for (user, calls), res in zip(items, results):
            f.write(json.dumps({"user": user, "calls": calls, "audit": res}, ensure_ascii=False) + "\n")
    print(f"{MODEL} {mode}: {len(results)} audited -> {out_path}")


if __name__ == "__main__":
    main()
