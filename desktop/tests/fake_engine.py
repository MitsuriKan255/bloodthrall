#!/usr/bin/env python3
"""A stand-in for `bin/bloodthrall --app`: speaks the same lines without a model, to test the window."""
import glob, json, os, subprocess, sys, time

HOME = os.environ.get("FAKE_HOME", "/tmp/bloodthrall-fake")
CHOICE = HOME + "/status.json"


def out(**m):
    sys.stdout.write(json.dumps({("is" if k == "is_" else k): v for k, v in m.items()}) + "\n")
    sys.stdout.flush()


def saved():
    try:
        with open(CHOICE) as f:
            return json.load(f)
    except OSError:
        return {"folder": "/Users/you/Bloodthrall", "use": "openrouter", "keys": ["openrouter", "openai", "anthropic", "deepseek", "mistral"]}


def keep(s):
    os.makedirs(HOME, exist_ok=True)
    with open(CHOICE + ".new", "w") as f:
        json.dump(s, f)
    os.replace(CHOICE + ".new", CHOICE)  # another one may be reading it


# The list of the real program, so that the window is seen with it.
KNOWN = [line.split("|") for line in subprocess.run([os.path.dirname(os.path.realpath(__file__)) + "/../../bloodthrall", "--providers"], capture_output=True, text=True).stdout.splitlines()]
args = sys.argv[1:]


def key_of(s, id):
    return "saved" if id in s["keys"] else next(("missing" if k[3] else "unneeded" for k in KNOWN if k[0] == id), "optional")


if args[:1] == ["status"]:
    s = saved()
    now = next((k for k in KNOWN if k[0] == s["use"]), [s["use"], s["use"].split("/")[2] if "/" in s["use"] else s["use"], "", "", s["use"]])
    print("folder %s\naddress %s\nprovider %s\nkey %s\nkeys %s\nversion 0.5.0" % (s["folder"], now[4], now[1], key_of(s, now[0]), now[3]))
    print("\n".join("known " + "|".join(k[:4] + [key_of(s, k[0])]) for k in KNOWN))
    sys.exit()
if args[:1] == ["run"]:
    for line in ["Building tips", "", "Bill      $48.50", "Tip       $7.28   (15 %)", "Total     $55.78", "", "3 people: $18.60, $18.59, $18.59"]:
        print(line, flush=True)
        time.sleep(0.05)
    time.sleep(float(os.environ.get("FAKE_RUN", "0")))
    sys.exit()
if args[:1] == ["folder"]:
    s = saved(); s["folder"] = args[1]; keep(s); print(args[1]); sys.exit()
if args[:1] == ["provider"]:
    s = saved(); s["use"] = args[1]; keep(s); sys.exit()
if args[:1] == ["key"]:
    good = "bad" not in sys.stdin.readline()
    s = saved(); s["keys"] += [args[1]] if good else []; keep(s)
    print("The key was saved." if good else args[1] + " rejected the key."); sys.exit(0 if good else 1)


def model(id, name, input=0.0, output=0.0, context=0, efforts=(), usual=""):
    return {"id": id, "name": name, "input": input, "output": output, "context": context, "priced": output > 0, "efforts": list(efforts), "usual": usual}


MODELS = {
    "openrouter": [model("deepseek/deepseek-v4.1-flash-1214", "DeepSeek V4.1 Flash 1214", 0.1, 0.4, 163840, ("none", "low", "high", "max"), "high"),
                   model("qwen/qwen3-coder", "Qwen3 Coder", 0.22, 0.95, 262144, ("none", "minimal", "low", "medium", "high", "xhigh", "max"), "medium"),
                   model("moonshotai/kimi-k2", "Kimi K2", 0.5, 2.4, 262144)] + [model("maker/model-%d" % i, "Example model %d" % i, 1, 2, 128000) for i in range(40)],
    "openai": [model("gpt-6", "", 0, 0, 0, ("low", "medium", "high", "xhigh"), "medium"), model("gpt-6-mini", "", 0, 0, 0, ("low", "medium", "high"), "medium")],
    "deepseek": [model("deepseek-chat", ""), model("deepseek-reasoner", "")],
    "ollama": [model("qwen3-coder:30b", "")],
}
if args[:1] == ["models"]:
    time.sleep(0.3)
    key = key_of(saved(), args[1])
    print("key " + key)
    if key == "saved":
        print("check " + {"anthropic": "rejected", "mistral": "unreachable"}.get(args[1], "valid"))
    if args[1] in MODELS or key != "saved":
        print(json.dumps({"is": "models", "models": MODELS.get(args[1], []), "error": "" if args[1] in MODELS else "It does not answer."}))
    sys.exit()

state = {"id": "20270101-101500-1", "title": "", "model": MODELS[args[args.index("--provider") + 1]][0]["id"] if "--provider" in args else MODELS["openrouter"][0]["id"], "effort": "", "project": "", "cost": 0.0, "priced": True, "learn": False, "plan": False, "run": "", "blood": "0.0.30", "tokens": 0, "edits_ok": False, "runs_ok": False, "deletes_ok": False}
for name, field in (("files", "edits_ok"), ("run", "runs_ok"), ("delete", "deletes_ok")):
    state[field] = any(a.startswith("--allow=") and name in a[8:].split(",") for a in args)
asked = 0
SESSIONS = [("20270101-101500-1", "Tip calculator with tests", "tips"), ("20261230-180000-2", "Round to the nearest cent", "tips"), ("20261229-120000-3", "Tables in the parser", "markdown"), ("20261229-090000-4", "Explain the tokenizer", "markdown"), ("20261228-090000-5", "Migrate to Blood 0.0.30", "orbit"), ("20261227-090000-6", "What is a namespace", "")]


SKILLS = [{"name": n, "about": a, "optional": False, "on": True, "source": ""} for n, a in (("blood", "Official Blood language skill"), ("privacy", "Finds keys and personal data before a project is shared"), ("review", "Reports defects in a project without changing it"))]
for path in sorted(glob.glob(os.path.dirname(os.path.realpath(__file__)) + "/../../share/catalog/*/SKILL.md")):
    with open(path) as f:
        head = dict(line.rstrip("\n").split(": ", 1) for line in f.read().split("---")[1].strip().splitlines())
    SKILLS.append({"name": head["name"], "about": head["description"].split(". ")[0], "optional": True, "on": False, "source": head["source"] + " · " + head["license"]})
skills_on = {"windows"}


def status():
    out(is_="status", **state)


def ask(title, detail="", session=True):
    global asked
    asked += 1
    out(is_="ask", id=asked, title=title, detail=detail, session=session)
    for line in sys.stdin:
        m = json.loads(line)
        if m["do"] == "answer" and m.get("id") == asked:
            return m["answer"]
        if m["do"] == "stop":
            return "stop"
        other(m)
    sys.exit()


def other(m):
    if m["do"] == "lists":
        out(is_="lists", folder=saved()["folder"], sessions=[{"id": a, "title": b, "project": c} for a, b, c in SESSIONS], projects=["tips", "markdown", "orbit"],
            skills=[dict(k, on=k["on"] or k["name"] in skills_on) for k in SKILLS])
    elif m["do"] == "skill":
        (skills_on.add if m["on"] else skills_on.discard)(m["name"])
        other({"do": "lists"})


def say(text):
    for i in range(0, len(text), 9):
        out(is_="text", text=text[i:i + 9])
        time.sleep(float(os.environ.get("FAKE_PACE", "0.02")))


DIFF = "tips/main.blood\n /// The tip in cents, rounded.\n pub fn tip(bill: u64, pct: u64) -> u64 {\n-    let mut cents = bill * pct\n+    let cents = bill * pct\n     (cents + 50) / 100\n }"


def work(text):
    state["title"], state["project"], state["run"] = state["title"] or text[:60], "tips", "panel"
    status()
    if state["plan"]:
        say("## Plan\n1. `tips/main.blood`: keep every amount in **whole cents**, so that nothing is lost\n2. `split`, that shares what is left over, one cent each\n3. Tests first: 0 people, one person, and $10.00 between 3\n4. Check and test\n\nNothing else in the project uses these functions.")
        return
    say("I'll write the arithmetic in **whole cents**, so no amount is ever lost, and round to the nearest one.\n\n1. The package\n2. `tip`, with its tests\n")
    out(is_="add", kind="step", text="created project tips")
    out(is_="add", kind="step", text="changed tips/main.blood (+10 -7)")
    out(is_="add", kind="failed", text="blood check tips: exit code 1")
    say("The compiler is right: `cents` never changes, so it does not need `mut`.\n\n```blood\nlet cents = bill * pct\n```\n")
    out(is_="add", kind="diff", text=DIFF)
    a = ask("Change tips/main.blood?")
    if a == "stop":
        out(is_="add", kind="note", text="Stopped. Enter a new request to continue."); return
    if a == "no":
        say("As you wish. Nothing was changed."); return
    out(is_="add", kind="step", text="changed tips/main.blood (+1 -1)")
    out(is_="add", kind="step", text="blood check tips")
    a = ask("Run the tests of tips?", "It changed and has not been tested since.")
    if a in ("yes", "always"):
        out(is_="add", kind="step", text="blood test tips: 3 passed")
    state["cost"], state["tokens"] = state["cost"] + 0.0006, 4200
    say("tips splits a bill with its tip. It works in whole cents and rounds to the nearest one.")


def long():
    """Many entries, to see how the window holds: only with FAKE_LONG."""
    for i in range(int(os.environ.get("FAKE_LONG", "0"))):
        out(is_="add", kind="user", text="Request %d" % i)
        out(is_="add", kind="reply", text="## Result %d\nThe function `tip` in `tips/main.blood` takes the **bill in cents** and the percentage, and it returns `u64`. It rounds to the nearest cent, as in `tip(4850, 15)`, which is **728**; a very long path like `std/collections/hash_map/with_a_very_long_name/and_more/of_it.blood` has to be cut somewhere.\n\n- Uses `let`, never **`let mut`**\n- Año, niño y 日本語のテキスト también caben en **la misma línea** aunque sea larga de verdad\n\n```blood\npub fn tip(bill: u64) -> u64 { bill }\n```" % i)
        out(is_="add", kind="step", text="blood check tips")


status()
long()
out(is_="done")
for line in sys.stdin:
    m = json.loads(line)
    if m["do"] != "send":
        other(m); continue
    text = m["text"]
    if text.startswith("/resume "):
        one = [s for s in SESSIONS if s[0] == text[8:]][0]
        state.update(id=one[0], title=one[1], project=one[2], run="panel" if one[2] else "", plan=False)
        out(is_="replace", entries=[{"kind": "user", "text": one[1]}, {"kind": "reply", "text": "This is how that conversation ended."}])
    elif text.startswith("/model "):
        if ask("Use %s?" % text[7:], "$0.22 in, $0.95 out per million tokens. Context: 262k tokens.", False) == "yes":
            state["model"] = text[7:]; out(is_="add", kind="note", text="Now using %s." % text[7:])
    elif text.startswith("/effort "):
        state["effort"] = "" if text[8:] == "default" else text[8:]
        out(is_="add", kind="note", text="Effort: %s." % text[8:])
    elif text.startswith("/learn"):
        state["learn"] = text.endswith("on") or (text == "/learn" and not state["learn"])
        out(is_="add", kind="note", text="Learning mode is %s." % ("on" if state["learn"] else "off"))
    elif text.startswith("/permissions "):
        _, name, how = text.split(" ")
        state[{"files": "edits_ok", "run": "runs_ok", "delete": "deletes_ok"}[name]] = how != "ask"
        out(is_="add", kind="note", text="Done: " + text)
    elif text.startswith("/undo"):
        out(is_="add", kind="note", text="Restored: tips/main.blood")
    elif text in ("/plan", "/build"):
        state["plan"] = text == "/plan"
        out(is_="add", kind="note", text="Plan mode." if state["plan"] else "Build mode.")
    elif text.startswith("/build "):
        state["plan"] = False
        work(text[7:])
    elif text.startswith("/"):
        out(is_="add", kind="note", text="Done: " + text)
    else:
        work(text)
    status()
    out(is_="done")
