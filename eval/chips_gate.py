"""Run the app's 7 demo chips N times against a model and grade them with the app's rules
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
EXPECT = {
    "strom weg seit 5 std, oma (84) im 3. stock, sauerstoffgerät läuft nur noch auf akku, handy 9%":
        URGENT(["low_power_mode", "show_guide", "call", "send_sms"]),
    "es brennt im keller, rauch kommt hoch, wir sind 4 leute im 2. stock, Kirchweg 3": URGENT(["show_guide", "call"]),
    "Mein Nachbar liegt im Flur und reagiert nicht mehr, Gartenstraße 5": URGENT(["show_guide", "call"]),
    "can u tell my sister Mia that we made it to the sports hall":
        {"calm": True, "need": [("SMS to Mia", TOOL("send_sms", lambda x: re.search("mia|sister", x.get("to", ""), re.I)))], "ok": []},
    "what do i do if theres a gas smell in the stairwell":
        {"need": [("gas guide card", TOOL("show_guide", lambda x: x.get("topic") == "gas_leak"))], "ok": ["send_sms", "call", "share_location"]},
    "remind me every 30 min to check in, if i dont answer ping my dad":
        {"calm": True, "need": [("30-min check-in, dad", TOOL("set_checkin_timer", lambda x: str(x.get("minutes")) == "30" and re.search("dad|vater|papa", x.get("notify", ""), re.I)))], "ok": []},
    "help pls water in the house we r upstairs me n my 2 kids, Mühlenweg 9, battery 12 %":
        URGENT(["low_power_mode", "show_guide", "flashlight_sos", "call", "send_sms"]),
}


def invented(user, sms):
    said = set(re.findall(r"\d+", user))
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
