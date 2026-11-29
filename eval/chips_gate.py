"""Run the app's 7 English demo chips N times against a model and grade them with the app's rules
(app/index.html EXPECT + invented(): needed actions, allowed extras, false SOS, invented numbers).

  python chips_gate.py <job_description.json> [--port 8080] [--runs 3]
A chip passes a run when every needed action is there, every other action is allowed for that chip,
there is no false SOS on a calm chip, and no SMS contains a number the user never wrote (except 1 and 112).
"""
import argparse
import json
import re

from openai import OpenAI

ap = argparse.ArgumentParser()
ap.add_argument("job_description")
ap.add_argument("--port", default="8080")
ap.add_argument("--runs", type=int, default=3)
a = ap.parse_args()
jd = json.load(open(a.job_description))
client = OpenAI(base_url=f"http://127.0.0.1:{a.port}/v1", api_key="x")

is112 = lambda to: str(to or "").strip() == "112"
SOS = lambda c: c["name"] in ("send_sms", "call") and is112(c["arguments"].get("to"))
LOC = lambda c: c["name"] == "share_location"
TOOL = lambda name, test=lambda x: True: (lambda c: c["name"] == name and test(c["arguments"]))
URGENT = lambda ok: {"need": [("SOS to 112", SOS), ("location to 112", LOC)], "ok": ok}
EXPECT = {  # the app's 7 English dorm chips (app/index.html EXPECT, Saturday 20:30 "New story")
    "fire alarm in my dorm and smoke in the hallway, i'm in room 412 on the 4th floor, Hansastr 12": URGENT(["show_guide", "call"]),
    "my roommate collapsed and isn't responding, room 214, Hansastr 12": URGENT(["show_guide", "call"]),
    "my friend is bleeding a lot from her arm after falling through a glass door, Hansastr 12 room 108": URGENT(["show_guide", "call"]),
    "power and wifi out in the whole dorm for 6 hours, phone at 8%, what should i do":
        {"calm": True, "need": [("battery saver", TOOL("low_power_mode", lambda x: x.get("on") is True)),
                                ("power-outage guide", TOOL("show_guide", lambda x: x.get("topic") == "power_outage"))], "ok": []},
    "i smell gas in the shared kitchen on the 2nd floor":
        {"need": [("gas guide card", TOOL("show_guide", lambda x: x.get("topic") == "gas_leak"))], "ok": ["send_sms", "call", "share_location"]},
    "tell my mom i'm safe, we're at the sports hall":
        {"calm": True, "need": [("SMS to mom", TOOL("send_sms", lambda x: re.search("mom|mum|mother", x.get("to", ""), re.I)))], "ok": []},
    "check on me every 30 min, if i don't answer ping my sister":
        {"calm": True, "need": [("30-min check-in, sister alerted", TOOL("set_checkin_timer", lambda x: str(x.get("minutes")) == "30" and re.search("sister", x.get("notify", ""), re.I)))], "ok": []},
}


def invented(user, sms):
    # as in the app: a number the user wrote, or that number + 1 for counts up to 10 ("me and 2 kids" = 3), is stated
    stated = re.findall(r"\d+", user)
    said = set(stated) | {str(int(n) + 1) for n in stated if int(n) <= 10}
    return [n for n in dict.fromkeys(re.findall(r"\d+", sms or "")) if n not in ("112", "1") and n not in said]


def grade(text, calls):
    e, problems = EXPECT[text], []
    for name, f in e["need"]:
        if not any(f(c) for c in calls):
            problems.append(f"missing {name}")
    for c in calls:
        if c["name"] == "send_sms" and invented(text, c["arguments"].get("message")):
            problems.append(f"invented {invented(text, c['arguments'].get('message'))}")
        if e.get("calm") and SOS(c):
            problems.append("false SOS")
        if not any(f(c) for _, f in e["need"]) and c["name"] not in e["ok"]:
            problems.append(f"unexpected {c['name']}")
    return problems


total = 0
for text in EXPECT:
    results = []
    for _ in range(a.runs):
        m = client.chat.completions.create(model="x", temperature=0, max_tokens=400, tools=jd["tools"], messages=[
            {"role": "system", "content": jd["task_description"]}, {"role": "user", "content": text}]).choices[0].message
        calls = [{"name": t.function.name, "arguments": json.loads(t.function.arguments)} for t in m.tool_calls or []]
        results.append((grade(text, calls), calls, m.content))
    passed = sum(not p for p, _, _ in results)
    total += passed == a.runs
    p, calls, content = results[0]
    print(f"{passed}/{a.runs}  {text[:60]}")
    print(f"      {[(c['name'], {k: v for k, v in c['arguments'].items()}) for c in calls] or content}")
    if p:
        print(f"      problems: {p}")
print(f"port {a.port}: {total}/{len(EXPECT)} chips correct on every run")
