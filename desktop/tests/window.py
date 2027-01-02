#!/usr/bin/env python3
"""The window against the real engine, in its sandbox, with a made-up OpenRouter, home and keychain.

    window.py <bloodthrall-desktop> [case...]     SHOTS=<folder> keeps the screenshots

It moves the window with the orders of `src/drive.blood`. It needs a screen: on Linux, `linux.sh`
next to this file makes one in a container.
"""
import json, os, shutil, subprocess, sys, threading, time, zlib

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE + "/../../tests")
import run  # noqa: E402
import term  # noqa: E402
import updates  # noqa: E402

WINDOW = os.path.realpath(sys.argv[1])
SHOTS = os.environ.get("SHOTS")
# Where the clicks go. On Linux the sidebars and the settings start higher, because the buttons of the window are not over them.
UP = 28 if run.LINUX else 0
# The desktop, which on macOS needs no names.
DESKTOP = {k: os.environ[k] for k in ("DISPLAY", "WAYLAND_DISPLAY", "XDG_RUNTIME_DIR", "XAUTHORITY", "DBUS_SESSION_BUS_ADDRESS") if run.LINUX and k in os.environ}


def screen(path):
    """What the screen of `screen.sh` shows: the window in `path`, and everything, with the title bar, in `screen.png`."""
    with open(os.environ["SCREEN"] + "/Xvfb_screen0", "rb") as f:
        data = f.read()
    head = [int.from_bytes(data[i * 4:i * 4 + 4], "big") for i in range(25)]
    wide, high, step, pixels = head[4], head[5], head[12], data[head[0] + head[19] * 12:]
    # The place is asked to the mouse, because `getwindowgeometry` counts the title bar twice.
    found = subprocess.run(["xdotool", "search", "--onlyvisible", "--class", "Bloodthrall", "getwindowgeometry", "--shell", "mousemove", "--window", "%1", "0", "0", "getmouselocation", "--shell", "mousemove", "restore"], capture_output=True, text=True).stdout
    at = dict(l.split("=") for l in found.split())
    x, y, w, h = (int(at[k]) for k in ("X", "Y", "WIDTH", "HEIGHT"))
    for name, (x, y, w, h) in ((path, (x, y, w, h)), (os.path.dirname(path) + "/screen.png", (0, 0, wide, high))):
        rows = bytearray()
        for n in range(y, y + h):
            row = bytearray(pixels[n * step + x * 4:n * step + (x + w) * 4])
            row[0::4], row[2::4], row[3::4] = row[2::4], row[0::4], b"\xff" * w
            rows += b"\0" + row
        with open(name, "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n")
            for kind, body in ((b"IHDR", w.to_bytes(4, "big") + h.to_bytes(4, "big") + b"\x08\x06\0\0\0"), (b"IDAT", zlib.compress(rows)), (b"IEND", b"")):
                f.write(len(body).to_bytes(4, "big") + kind + body + zlib.crc32(kind + body).to_bytes(4, "big"))


def listen(p):
    for line in p.stdout:
        p.said.append(line)
        if line.startswith("drive: shot "):
            screen(line.split(" ", 2)[2].strip())


def finish(p, timeout):
    p.wait(timeout=timeout)
    p.listener.join()
    out = "".join(p.said)
    assert p.returncode == 0 and "gave up" not in out, out
    return out


def window(c, launcher, orders, home=None, prefs=None, wait=True, program=WINDOW, **more):
    home = home or c.dir + "/home"
    os.makedirs(home + "/.config/bloodthrall", exist_ok=True)
    # The engine has the real compiler; the window only looks whether there is one.
    if not os.path.exists(home + "/.blood/bin/blood"):
        os.makedirs(home + "/.blood/bin")
        open(home + "/.blood/bin/blood", "w").close()
    if prefs != "none":
        with open(home + "/.config/bloodthrall/desktop.json", "w") as f:
            json.dump(prefs or {"met": True}, f)
    with open(c.dir + "/orders.txt", "w") as f:
        f.write("\n".join(o.replace("SHOT", SHOTS or c.dir) for o in orders))
    env = {"HOME": home, "PATH": "/usr/bin:/bin", "LANG": "en_US.UTF-8", "BLOODTHRALL_DRIVE": c.dir + "/orders.txt", **DESKTOP, **more}
    if launcher:
        env["BLOODTHRALL_BIN"] = launcher
    p = subprocess.Popen([program], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    p.said, p.listener = [], threading.Thread(target=listen, args=(p,))
    p.listener.start()
    return finish(p, 60) if wait else p


LAUNCHER = """#!%s
import json, os, sys
WORK, DEFAULT, KNOWN, ENGINES = json.loads(%r)
args = sys.argv[1:]
id = args[args.index("--provider") + 1] if "--provider" in args else args[1] if len(args) > 1 else ""
if args[0] == "status":
    now = open(DEFAULT).read()
    one = [k for k in KNOWN if k[0] == now][0]
    print("folder %%s\\naddress %%s\\nprovider %%s\\nkey saved\\nversion 0.0.0" %% (WORK, one[4], one[1]))
    for k in KNOWN:
        print("known " + "|".join(k[:4] + ["saved" if k[0] in ENGINES else "missing" if k[3] else "unneeded"]))
elif args[0] == "provider":
    open(DEFAULT, "w").write(id)
elif args[0] == "models" and id not in ENGINES:
    print('key unneeded\\n{"is":"models","models":[],"error":"It does not answer."}')
else:
    cmd, env = ENGINES[id]
    os.chdir(WORK)
    if args[0] == "models":
        print("key saved\\ncheck valid", flush=True)
        os.execve(cmd[0], cmd + ["--models"], env)
    os.execve(cmd[0], cmd + [a for a in args if a not in ("--provider", id)], env)
"""


def engine(c, other=None):
    """What `bin/bloodthrall` does, with the folders and the server of the case. `other` is a case whose server is OpenAI."""
    known = subprocess.run([term.PROGRAM + "/bloodthrall", "--providers"], capture_output=True, text=True).stdout.splitlines()
    first = c.plain or "openrouter"
    engines = {first: term.Term.command(c.work, c.settings, c.api, [], plain=c.plain)}
    if other:
        engines["openai"] = term.Term.command(c.work, c.settings, other.api, [], plain="openai")
    with open(c.dir + "/default", "w") as f:
        f.write(first)
    path = c.dir + "/launcher"
    with open(path, "w") as f:
        f.write(LAUNCHER % (sys.executable, json.dumps([c.work, c.dir + "/default", [k.split("|") for k in known], engines])))
    os.chmod(path, 0o755)
    return path


def alive(c):
    """Whatever the window left behind: engines without a parent, or launchers of this case."""
    for _ in range(20):
        out = subprocess.run(["ps", "-axo", "pid=,ppid=,command="], capture_output=True, text=True).stdout
        left = [l for l in out.splitlines() if ("/bloodthrall --app" in l and l.split()[1] == "1") or (c.dir in l and "server.py" not in l)]
        if not left:
            break
        time.sleep(0.1)
    return left


def colors(path, left, top, right, bottom):
    """The colors of a piece of a screenshot: a PNG of 8 bits with transparency."""
    with open(path, "rb") as f:
        data = f.read()
    wide, at, packed = int.from_bytes(data[16:20], "big") * 4, 8, b""
    assert data[24:29] == b"\x08\x06\0\0\0", "another kind of PNG"
    while at < len(data):
        size = int.from_bytes(data[at:at + 4], "big")
        if data[at + 4:at + 8] == b"IDAT":
            packed += data[at + 8:at + 8 + size]
        at += size + 12
    raw, above, found = zlib.decompress(packed), bytes(wide), []
    for y in range(bottom):
        kind, row = raw[y * (wide + 1)], bytearray(raw[y * (wide + 1) + 1:(y + 1) * (wide + 1)])
        for x in range(wide if kind else 0):
            a, b, d = row[x - 4] if x > 3 else 0, above[x], above[x - 4] if x > 3 else 0
            near = min((a, b, d), key=lambda n: abs(a + b - d - n))
            row[x] = (row[x] + (0, a, b, (a + b) // 2, near)[kind]) & 255
        above = row
        if y >= top:
            found += [tuple(row[x * 4:x * 4 + 3]) for x in range(left, right)]
    return found


def builds_a_program(c):
    """Asks, approves, tests, comes back to it from the sidebar."""
    window(c, engine(c), ["idle", "type make a program that greets", "key enter", "asks", "wait 800", "shot SHOT/real-1.png", "key enter",
                          "wait 700", "asks", "wait 800", "shot SHOT/real-2.png", "key cmd+enter", "wait 700", "asks", "wait 800", "key cmd+enter", "idle", "wait 500", "shot SHOT/real-3.png",
                          "key cmd+n", "idle", "wait 300", "click 80 %d" % (163 - UP), "idle", "wait 500", "shot SHOT/real-4.png", "quit"])
    assert c.read("greeter/main.blood") == run.MAIN and c.read("greeter/greeter_tests.blood") == run.TESTS
    assert not alive(c), alive(c)


builds_a_program.script = run.build_a_program.script


def denies(c):
    """Deny, and then close the window with a question open: nothing is written."""
    window(c, engine(c), ["idle", "type make a program that greets", "key enter", "asks", "wait 800", "key cmd+back", "wait 900", "quit"])
    assert not c.exists("greeter/package.blood") and not c.exists("greeter")
    assert not alive(c), alive(c)


denies.script = run.build_a_program.script


def permissions(c):
    """What is always allowed does not ask: one since the start, the other chosen in the settings."""
    window(c, engine(c), ["idle", "key cmd+,", "wait 300", "click 95 %d" % (271 - UP), "wait 300", "shot SHOT/allow-1.png", "click 1051 %d" % (108 - UP), "idle", "wait 300", "shot SHOT/allow-2.png", "key esc", "wait 300",
                          "type make a program that greets", "key enter", "idle", "wait 500", "shot SHOT/allow-3.png", "quit"], prefs={"met": True, "always": "run"})
    with open(c.dir + "/home/.config/bloodthrall/desktop.json") as f:
        assert json.load(f)["always"] == "files,run"
    assert c.read("greeter/main.blood") == run.MAIN and c.read("greeter/greeter_tests.blood") == run.TESTS
    assert not alive(c), alive(c)


permissions.script = run.build_a_program.script


def two_providers(c):
    """One conversation with a model of each provider, and later it opens with the last one."""
    other = run.Case(script=[{"text": "Second answer."}, {"text": "Third answer."}], plain="openai")
    try:
        def asked(case):
            with open(case.log) as f:
                return [json.loads(l) for l in f]
        launcher, kept = engine(c, other), c.dir + "/home/.config/bloodthrall/desktop.json"
        window(c, launcher, ["idle", "type my first question", "key enter", "wait 300", "idle", "wait 300", "shot SHOT/two-1.png", "click 560 777", "wait 2000", "shot SHOT/two-2.png",
                             "type gpt", "wait 300", "key enter", "wait 300", "idle", "wait 300", "type my second question", "key enter", "wait 300", "idle", "wait 400", "shot SHOT/two-3.png", "quit"])
        # Each server only got its own question, and the second one the whole conversation.
        first, second = asked(c), asked(other)
        assert len(first) == len(second) == 1 and "second question" not in json.dumps(first)
        assert all(t in json.dumps(second) for t in ("my first question", "First answer", "my second question")) and second[0]["model"] == "gpt-5.4", second
        with open(kept) as f:
            prefs = json.load(f)
        assert [p[1] for p in prefs["places"]] == ["openai"] and [r[0] for r in prefs["recent"]] == ["openai", "openrouter"], prefs
        assert open(c.dir + "/default").read() == "openai" and len([n for n in os.listdir(c.settings + "/sessions") if n.endswith(".jsonl")]) == 1, os.listdir(c.settings + "/sessions")
        with open(c.dir + "/default", "w") as f:
            f.write("openrouter")
        window(c, launcher, ["idle", "wait 300", "click 80 %d" % (163 - UP), "wait 300", "idle", "wait 300", "type my third question", "key enter", "wait 300", "idle", "wait 300", "shot SHOT/two-4.png", "quit"], prefs=prefs)
        assert len(asked(c)) == 1 and len(asked(other)) == 2 and "my third question" in json.dumps(asked(other)[1])
        assert not alive(c), alive(c)
    finally:
        other.close()


two_providers.script = [{"text": "First answer.\n\n```blood\nlet a = 1\n```\n"}]


def first_steps(c):
    """The real launcher: the welcome, a theme, and without a key it asks for it, saves it in the Keychain, verifies it and starts."""
    app, home, cmd = run.made_up_launcher(c)
    os.makedirs(c.dir + "/projects")
    done = subprocess.run(cmd + ["folder", c.dir + "/projects"], env={"HOME": home, "PATH": "/usr/bin:/bin", **DESKTOP}, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    window(c, cmd[0], ["wait 1500", "shot SHOT/welcome-1.png", "key enter", "wait 300", "click 870 %d" % (130 - UP), "wait 300", "shot SHOT/welcome-2.png", "key enter", "wait 400", "shot SHOT/first-1.png", "click 500 659", "wait 200", "type sk-or-good-made-up", "wait 200", "shot SHOT/first-2.png", "click 934 659", "wait 2000", "shot SHOT/first-3.png",
                       "click 933 747", "wait 300", "idle", "wait 300", "type are you there", "key enter", "wait 300", "idle", "wait 500", "shot SHOT/first-4.png", "quit"], home=home, prefs="none")
    # The mark of "Verified" under the name of the provider. Before it there was none.
    marks = [sum(g > 140 and g > r + 60 and g > b + 40 for r, g, b in colors("%s/first-%d.png" % (SHOTS or c.dir, n), 362, 365, 376, 378)) for n in (2, 3)]
    assert marks[0] == 0 and marks[1] > 30, "the key was not verified: %s" % marks
    # Past the screen of the key there is a session, and it answers.
    asked = [b["messages"][-1]["content"] for b in c.bodies()] if os.path.exists(c.log) else []
    assert len(asked) == 1 and "are you there" in str(asked[0]), "it did not start: %s" % asked
    with open(c.dir + "/server.txt") as f:
        assert "get /api/v1/models" in f.read(), "the models were not asked to the server of the case"
    with open(home + "/.config/bloodthrall/desktop.json") as f:
        kept = json.load(f)
    assert kept["met"] and kept["colors"].startswith("#0B120D"), kept
    with open(c.dir + "/keychain") as f:
        assert "sk-or-good-made-up" in f.read()
    for name in ("curl-args", "security-args"):
        with open(c.dir + "/" + name) as f:
            assert "sk-or-good" not in f.read(), name
    for root, _, files in os.walk(home):
        for name in files:
            with open(os.path.join(root, name), "rb") as f:
                assert b"sk-or-good-made-up" not in f.read(), name
    assert not alive(c), alive(c)


first_steps.script = [{"text": "Yes, I am here."}]


def with_launcher(c):
    """The real launcher, ready to work, with the real compiler."""
    app, home, cmd = run.made_up_launcher(c)
    os.symlink(run.HOME + "/.blood", home + "/.blood")
    c.work = home + "/projects"
    for args, typed in ((["folder", c.work], ""), (["key", "--stdin"], "sk-or-good-made-up\n")):
        done = subprocess.run(cmd + args, input=typed, env={"HOME": home, "PATH": "/usr/bin:/bin", **DESKTOP}, capture_output=True, text=True)
        assert done.returncode == 0, done.stderr
    return cmd[0], home


def plans_builds_and_runs(c):
    """Plan offers the model nothing that changes, one button builds it, and Run shows what the program says."""
    launcher, home = with_launcher(c)
    window(c, launcher, ["idle", "key cmd+p", "wait 300", "type a program that greets", "key enter", "wait 300", "idle", "wait 400", "shot SHOT/plan-1.png", "click 457 232", "wait 300", "idle", "wait 400",
                         "key cmd+r", "ran", "wait 300", "output " + c.dir + "/said", "shot SHOT/plan-2.png"]
           + (["click 1092 605", "ran", "wait 300", "output " + c.dir + "/command", "shot SHOT/plan-3.png"] if run.LINUX else []) + ["quit"], home=home, prefs={"met": True, "always": "files,run"})
    bodies = c.bodies()
    tools = [[f["function"]["name"] for f in b["tools"]] for b in bodies]
    assert "write_file" not in tools[0] and "write_file" in tools[1], tools
    assert "Build this plan." in json.dumps(bodies[1]["messages"][-1]), bodies[1]["messages"][-1]
    assert c.read("greeter/main.blood") == run.MAIN
    with open(c.dir + "/said") as f:
        assert f.read() == "Ended with code 0\nHello, blood!\n"
    if run.LINUX:
        with open(c.dir + "/command") as f:
            said = f.read()
        assert said.startswith("To be run in a terminal\n") and said.rstrip().endswith("/bin/bloodthrall run greeter"), said
    assert not alive(c), alive(c)


plans_builds_and_runs.script = [{"text": "## Plan\n1. A package called `greeter`\n2. `greet`, with its test"}] + run.build_a_program.script

BEAT = """namespace greeter

pub fn main() needs { std.sys.Fs, std.sys.Stdio } fails { std.sys.IoError } {
    let n = 0u64
    while true {
        n += 1
        if n % 40000000 != 0 { continue }
        std.sys.write_text("beat", "${n / 40000000}")?
        std.sys.Stdio.write_out("beat ${n / 40000000}\\n")?
    }
}
"""


def stops_what_it_runs(c):
    """Stop, starting it again and closing the window end the program for real. What does not compile says why."""
    launcher, home = with_launcher(c)
    c.project(BEAT)
    beat = c.work + "/greeter/beat"

    def silent():
        """Whether nobody writes any more."""
        before = open(beat).read()
        time.sleep(0.6)
        return open(beat).read() == before

    orders = ["idle", "type /project greeter", "key enter", "wait 300", "idle", "wait 300", "key cmd+r", "wait 7000"]
    window(c, launcher, orders + ["output " + c.dir + "/on", "shot SHOT/stop-1.png", "click 1242 605", "ran", "wait 300", "output " + c.dir + "/off", "shot SHOT/stop-2.png", "wait 1000", "quit"], home=home)
    with open(c.dir + "/on") as f:
        said = f.read()
    assert said.startswith("\nbeat 1\nbeat 2\n"), said[:300]
    with open(c.dir + "/off") as f:
        said = f.read()
    last = int(said.split()[-1])
    assert said.startswith("Stopped\n") and int(open(beat).read()) <= last + 20 and silent(), said[-200:]
    os.remove(beat)
    window(c, launcher, orders + ["key cmd+r", "wait 3000", "quit"], home=home)
    assert os.path.exists(beat) and silent() and not alive(c), alive(c)
    with open(c.work + "/greeter/main.blood", "w") as f:
        f.write("namespace greeter\n\npub fn main() { nothing() }\n")
    window(c, launcher, orders[:-1] + ["ran", "output " + c.dir + "/wrong", "shot SHOT/stop-3.png", "quit"], home=home)
    with open(c.dir + "/wrong") as f:
        said = f.read()
    assert said.startswith("Ended with code ") and "code 0" not in said and "nothing" in said, said


# What only reaches with internet: on macOS, who finds the addresses; on Linux, the rest of the computer.
PROBE = "import socket,sys; mac = sys.platform == 'darwin'; s = socket.socket(socket.AF_UNIX if mac else socket.AF_INET); print('way out:', 'shut' if s.connect_ex('/private/var/run/mDNSResponder' if mac else ('127.0.0.1', PORT)) else 'open')"


def turns_off_internet(c):
    """The switch is kept out of the sandbox, the session in use says that it is older, and Run follows it at once."""
    launcher, home = with_launcher(c)
    python = "/usr/bin/python3" if run.LINUX else sys.executable
    c.project(run.STARTER.replace("std.os.args()", '["%s", "-c", "%s"]' % (python, PROBE.replace("PORT", c.api.split(":")[2].split("/")[0]))))
    window(c, launcher, ["idle", "type /project greeter", "key enter", "wait 300", "idle", "key cmd+r", "ran", "wait 300", "output " + c.dir + "/on",
                         "key cmd+,", "wait 300", "click 95 %d" % (271 - UP), "wait 400", "shot SHOT/internet-1.png", "click 1067 %d" % (347 - UP), "wait 1500", "shot SHOT/internet-2.png",
                         "key esc", "wait 300", "key cmd+r", "ran", "wait 300", "output " + c.dir + "/off", "shot SHOT/internet-3.png", "quit"], home=home)
    with open(home + "/.config/bloodthrall/internet") as f:
        assert f.read() == "off\n"
    with open(c.dir + "/on") as a, open(c.dir + "/off") as b:
        said = a.read(), b.read()
    assert "way out: open" in said[0] and "way out: shut" in said[1], said
    assert not alive(c), alive(c)


# What the launcher says about updates, in the place of the real one, which has its own tests.
UPDATES = '''if args[0] == "update":
    import select, time
    open(%r, "a").write(" ".join(args[1:]) + "\\n")
    if args[1] == "check":
        print("update can yes\\nupdate automatic on\\nupdate checked 0\\nupdate latest 9.9.9\\nupdate needs 0.0.31\\nupdate note - Updates from inside the program, in Settings > Updates. Only a version signed by its author is installed, and nothing is downloaded until you ask for it.\\nupdate note - Internet access for programs can be turned off in the permissions.")
    if args[1] == "get":
        for n in range(0, 101, 4):
            print("progress %%d" %% n, flush=True)
            if select.select([sys.stdin], [], [], 0.08)[0]:
                sys.exit(1)
    sys.exit()
if args[0] == "status":
    print("update can yes\\nupdate automatic on")
'''


def updates_itself(c):
    """A new version: the button, the section, the download, a cancel, and a restart that waits for the agent and keeps the sessions."""
    launcher, asked, home = engine(c), c.dir + "/asked", c.dir + "/home"
    with open(launcher) as f:
        text = f.read()
    with open(launcher, "w") as f:
        f.write(text.replace('if args[0] == "status":', UPDATES % asked + 'if args[0] == "status":', 1))
    window(c, launcher, ["idle", "updated", "wait 400", "shot SHOT/update-1.png", "type what is it", "key enter", "wait 400", "idle", "wait 400", "shot SHOT/update-2.png",
                         "size 900 560", "wait 500", "shot SHOT/update-8.png", "size 1280 820", "wait 500",
                         "click 1200 22", "wait 500", "shot SHOT/update-3.png", "click %d %d" % UPDATE_BUTTON, "wait 900", "shot SHOT/update-4.png", "click %d %d" % UPDATE_BUTTON, "updated", "wait 300",
                         "click %d %d" % UPDATE_BUTTON, "wait 300", "updated", "wait 300", "shot SHOT/update-5.png",
                         "key esc", "wait 300", "type again", "key enter", "wait 100", "type not sent yet", "click 1200 22", "wait 200", "click %d %d" % UPDATE_BUTTON, "wait 300", "shot SHOT/update-6.png", "wait 20000", "quit"], home=home)
    with open(asked) as f:
        assert f.read().split("\n") == ["check", "get 9.9.9", "get 9.9.9", "restart", ""], "the orders are not those"
    with open(home + "/.config/bloodthrall/desktop.json") as f:
        kept = json.load(f)
    assert len(kept["open"]) == 1 and kept["open"][0][1:] == ["openrouter", "not sent yet", "front"], kept["open"]
    last = json.dumps(c.bodies()[-1]["messages"])
    assert "again" in last, last
    # The new one opens what there was.
    window(c, launcher, ["idle", "updated", "wait 600", "shot SHOT/update-7.png", "key enter", "wait 400", "idle", "quit"], home=home, prefs=kept)
    last = json.dumps(c.bodies()[-1]["messages"])
    assert "what is it" in last and "not sent yet" in last, last
    with open(home + "/.config/bloodthrall/desktop.json") as f:
        assert "open" not in json.load(f)
    assert not alive(c), alive(c)


updates_itself.script = [{"text": "It is a small program."}, {"text": "Still the same.", "pause": 3}, {"text": "The third."}]
UPDATE_BUTTON = (478, 420 - UP)


def shows_an_estimate(c):
    """What Anthropic costs, over the session and in the list of models, also in a narrow window and with many sessions."""
    window(c, engine(c), ["idle", "type /model opus", "key enter", "wait 300", "idle", "type one", "key enter", "wait 300", "idle", "type /cost", "key enter", "wait 300", "idle", "wait 300", "shot SHOT/cost-1.png",
                          "type two", "key enter", "wait 1200", "key esc", "wait 300", "idle", "wait 300", "shot SHOT/cost-2.png", "size 900 560", "wait 500", "shot SHOT/cost-3.png",
                          "key cmd+,", "wait 300", "click 95 %d" % (238 - UP), "wait 500", "shot SHOT/cost-4.png", "size 1120 800", "wait 500", "shot SHOT/cost-5.png", "click 95 %d" % (106 - UP), "wait 400", "shot SHOT/cost-6.png", "quit"])
    with open(c.settings + "/sessions/" + os.listdir(c.settings + "/sessions")[0]) as f:
        kept = json.loads(f.readline())
    assert abs(kept["cost"] - 0.036) < 0.0001 and kept["estimated"] and kept["partial"], kept
    assert not alive(c), alive(c)


shows_an_estimate.plain = "anthropic"
shows_an_estimate.script = [run.estimated_cost.script[0], run.estimated_cost.script[3]]


def turns_on_a_skill(c):
    """One click in the settings, and the next message already has it."""
    window(c, engine(c), ["idle", "type first", "key enter", "wait 300", "idle", "key cmd+,", "wait 300", "click 95 %d" % (337 - UP), "wait 400", "shot SHOT/skills-1.png", "click 1068 %d" % (475 - UP), "wait 400", "shot SHOT/skills-2.png",
                          "key esc", "wait 300", "type second", "key enter", "wait 300", "idle", "quit"])
    with open(c.settings + "/settings.json") as f:
        assert json.load(f)["skills"] == ["design-first"]
    first, second = [json.dumps(b["messages"][0]) for b in c.bodies()]
    assert "design-first" not in first and "design-first" in second, second[-600:]
    assert not alive(c), alive(c)


turns_on_a_skill.script = [{"text": "One."}, {"text": "Two."}]


def packaged(c):
    """The finished app, if WINDOW is inside one, with its own launcher and a server on this computer."""
    if "/Contents/MacOS/" not in WINDOW and "/bloodthrall-desktop/bin/" not in WINDOW:
        return print("     not an app: skipped")
    launcher = os.path.realpath(WINDOW + "/../../Resources/bloodthrall/bin/bloodthrall")
    home = c.dir + "/home"
    os.makedirs(c.dir + "/projects")
    os.makedirs(home)
    for args in (["folder", c.dir + "/projects"], ["provider", c.api]):
        done = subprocess.run([launcher] + args, env={"HOME": home, "PATH": "/usr/bin:/bin", **DESKTOP}, capture_output=True, text=True)
        assert done.returncode == 0, done.stderr
    never_looks(home)
    p = window(c, "", ["idle", "wait 500", "shot SHOT/app-1.png", "wait 9000", "click 600 458", "wait 1500", "shot SHOT/app-3.png", "type gemma", "wait 300", "key enter", "wait 300", "idle", "wait 500", "shot SHOT/app-4.png", "type hello", "key enter", "wait 400", "idle", "wait 400", "shot SHOT/app-2.png", "quit"], home=home, wait=False)
    time.sleep(4)
    def used():
        h, m = subprocess.run(["ps", "-o", "time=", "-p", str(p.pid)], capture_output=True, text=True).stdout.strip().rsplit(":", 1)
        return int(h.split(":")[-1]) * 60 + float(m)
    before = used()
    time.sleep(5)
    print("     idle: %.1f %% of one processor" % ((used() - before) / 5 * 100))
    for l in subprocess.run(["ps", "-axo", "rss=,command="], capture_output=True, text=True).stdout.splitlines():
        if WINDOW in l or "/bloodthrall --app" in l:
            print("     %.0f MB  %s" % (int(l.split()[0]) / 1024, l.split(None, 1)[1][:60]))
    finish(p, 40)
    with open(c.log) as f:
        asked = [json.loads(l) for l in f]
    assert asked and all(a["model"] == "gemma:latest" for a in asked), [a["model"] for a in asked]
    assert not alive(c), alive(c)


packaged.plain = True


def never_looks(home):
    """The real launcher does not ask GitHub for updates by itself."""
    os.makedirs(home + "/.config/bloodthrall/updates", exist_ok=True)
    with open(home + "/.config/bloodthrall/updates/automatic", "w") as f:
        f.write("off\n")


def updates_the_app(c):
    """The finished app replaces itself with a release that is served and signed here, and opens again with its session."""
    if "/Contents/MacOS/" not in WINDOW and "/bloodthrall-desktop/bin/" not in WINDOW:
        return print("     not an app: skipped")
    mac = not run.LINUX
    source = WINDOW.split("/Contents/MacOS/")[0] if mac else WINDOW.split("/bin/")[0]
    inside, name = ("/Contents/Resources/bloodthrall", "Bloodthrall.app") if mac else ("/Resources/bloodthrall", "bloodthrall-desktop")
    site, key, home, apps = updates.Site(c.dir + "/site"), c.dir + "/key.pem", c.dir + "/home", c.dir + "/Apps"
    public = updates.make_key(key)
    place, new = apps + "/" + name, c.dir + "/image/" + name

    def copy(to, version=None):
        shutil.copytree(source, to, symlinks=True)
        updates.with_key(to + inside + "/install.sh", public)
        if version:
            os.rename(to + inside + "/bloodthrall", to + inside + "/real")
            with open(to + inside + "/bloodthrall", "w") as f:
                f.write(updates.SAYS % version)
            os.chmod(to + inside + "/bloodthrall", 0o755)
        if mac:
            subprocess.run(["codesign", "--force", "--sign", "-", to], check=True, capture_output=True)

    copy(place)
    copy(new, "9.9.9")
    if mac:
        subprocess.run(["hdiutil", "create", "-quiet", "-volname", "Bloodthrall", "-srcfolder", c.dir + "/image", "-fs", "HFS+", "-format", "UDZO", site.folder + "/bloodthrall-desktop-macos-arm64.dmg"], check=True)
    else:
        subprocess.run(["tar", "-czf", site.folder + "/" + updates.FILE.replace("bloodthrall-", "bloodthrall-desktop-"), name], cwd=c.dir + "/image", check=True)
    with open(site.folder + "/NOTES.txt", "w") as f:
        f.write("- Something new.\n")
    updates.write_list(site.folder, key, "9.9.9")
    never_looks(home)
    launcher = place + inside + "/bin/bloodthrall"

    def version():
        return subprocess.run([launcher, "--version"], env={"HOME": home, "PATH": "/usr/bin:/bin"}, capture_output=True, text=True).stdout.strip()

    now = version()
    for args in (["folder", c.dir + "/projects"], ["provider", c.api]):
        subprocess.run([launcher] + args, env={"HOME": home, "PATH": "/usr/bin:/bin", **DESKTOP}, check=True, capture_output=True)
    os.makedirs(c.dir + "/projects", exist_ok=True)
    button = (478, 329 - UP)
    program = place + ("/Contents/MacOS/" if mac else "/bin/") + "Bloodthrall"
    try:
        p = window(c, "", ["idle", "type /model gemma:latest", "key enter", "wait 300", "idle", "type hello", "key enter", "wait 300", "idle", "key cmd+,", "wait 300", "click 120 %d" % (403 - UP), "wait 300", "click 1040 %d" % (108 - UP), "wait 200", "updated", "wait 300", "shot SHOT/app-update-1.png",
                           "click %d %d" % button, "wait 300", "updated", "wait 300", "shot SHOT/app-update-2.png", "click %d %d" % button, "wait 20000", "quit"], home=home, wait=False, program=program, BLOODTHRALL_RELEASE=site.address)
        time.sleep(3)
        # The orders for the one that opens next.
        last = (SHOTS or c.dir) + "/app-update-3.png"
        if os.path.exists(last):
            os.remove(last)
        with open(c.dir + "/orders.txt", "w") as f:
            f.write("\n".join(["idle", "wait 1000", "shot " + last, "type and now", "key enter", "wait 400", "idle", "quit"]))
        said = finish(p, 60)
        for _ in range(300):
            if len(c.bodies()) == 2:
                break
            time.sleep(0.1)
        assert version() == "9.9.9" and now != "9.9.9", (version(), said, os.listdir(apps))
        assert sorted(os.listdir(apps)) == [name], os.listdir(apps)
        assert not os.path.exists(home + "/.config/bloodthrall/updates/failed")
        last = json.dumps(c.bodies()[-1]["messages"])
        assert len(c.bodies()) == 2 and "hello" in last and "and now" in last, last
        time.sleep(1)
        assert not alive(c), alive(c)
    finally:
        site.shutdown()
        if mac:  # the system remembers every app that was opened
            subprocess.run(["/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister", "-u", place], capture_output=True)


updates_the_app.plain = True
updates_the_app.script = [{"text": "Hello."}, {"text": "The same as before."}]


def a_linux_desktop(c):
    """Only on Linux: the real keyboard, mouse and clipboard, the window to choose a folder, and what happens without a screen or Vulkan."""
    if not run.LINUX:
        return print("     not Linux: skipped")

    def x(*args, **more):
        return subprocess.run(args, capture_output=True, text=True, timeout=20, **more)

    def until(what, seconds=15):
        for _ in range(seconds * 5):
            if what():
                return
            time.sleep(0.2)
        screen((SHOTS or c.dir) + "/linux-failed.png")
        raise AssertionError("it did not happen")

    def find(*how):
        return x("xdotool", "search", "--onlyvisible", *how).stdout.split()

    launcher = engine(c)
    with open(launcher) as f:
        text = f.read()
    asked = c.dir + "/folder-asked"
    # The folder goes to the real script of Linux. What it answers is only noted down.
    text = text.replace('elif args[0] == "provider":', 'elif args[0] == "desktop":\n    os.execv(%r, sys.argv[1:])\nelif args[0] == "folder":\n    open(%r, "w").write(id)\nelif args[0] == "provider":' % (os.path.realpath(HERE + "/../../share/desktop-linux"), asked), 1)
    with open(launcher, "w") as f:
        f.write(text)
    p = window(c, launcher, ["wait 600"], wait=False)
    try:
        until(lambda: find("--class", "Bloodthrall"))
        win = find("--class", "Bloodthrall")[-1]
        time.sleep(3)
        x("xdotool", "windowfocus", "--sync", win, "type", "--delay", "40", "what is it")
        x("xdotool", "key", "Return")
        until(lambda: os.path.exists(c.log) and c.bodies())
        assert "what is it" in json.dumps(c.bodies()[0])
        time.sleep(1.5)
        screen((SHOTS or c.dir) + "/linux-1.png")
        x("xdotool", "mousemove", "--window", win, "440", "158", "click", "1")
        time.sleep(0.8)
        copied = x("xclip", "-selection", "clipboard", "-t", "UTF8_STRING", "-o").stdout
        assert copied.strip() == "It is a señal.", repr(copied)
        x("xdotool", "mousemove", "--window", win, "560", "734", "click", "1", "key", "ctrl+v")
        time.sleep(0.5)
        x("xdotool", "key", "Return")
        until(lambda: len(c.bodies()) == 2)
        assert "It is a señal." in str(c.bodies()[1]["messages"][-1]["content"]), c.bodies()[1]
        time.sleep(1)
        x("xdotool", "key", "ctrl+comma")
        time.sleep(0.6)
        x("xdotool", "mousemove", "--window", win, "1048", "310", "click", "1")
        until(lambda: find("--name", "Work folder"))
        time.sleep(1)
        screen((SHOTS or c.dir) + "/linux-2.png")
        # Its button to accept, in the corner. It starts in the home folder.
        box = find("--name", "Work folder")[-1]
        size = dict(l.split("=") for l in x("xdotool", "getwindowgeometry", "--shell", box).stdout.split())
        x("xdotool", "mousemove", "--window", box, str(int(size["WIDTH"]) - 40), str(int(size["HEIGHT"]) - 32), "click", "1")
        until(lambda: os.path.exists(asked))
        time.sleep(0.2)
        with open(asked) as f:
            chosen = f.read()
        assert chosen.rstrip("/") == c.dir + "/home", chosen
        x("xdotool", "windowfocus", "--sync", win, "key", "ctrl+q")
        finish(p, 10)
    finally:
        p.kill()
    assert not alive(c), alive(c)
    env = {"HOME": c.dir + "/home", "PATH": c.dir, "BLOODTHRALL_BIN": launcher}
    for name, more in (("no screen", {}), ("no Vulkan", {**DESKTOP, "VK_DRIVER_FILES": "/nowhere", "VK_ICD_FILENAMES": "/nowhere"})):
        with open(launcher, "w") as f:
            f.write('#!/bin/sh\necho "$*" >> %s/said\n' % c.dir)
        r = x(WINDOW, env={**env, **more})
        with open(c.dir + "/said") as f:
            assert r.returncode == 1 and "desktop broken" in f.read(), (name, r)
        os.remove(c.dir + "/said")


a_linux_desktop.script = [{"text": "It is a señal."}, {"text": "Yes."}]

CASES = [builds_a_program, denies, permissions, two_providers, first_steps, plans_builds_and_runs, stops_what_it_runs, turns_on_a_skill, turns_off_internet, updates_itself, shows_an_estimate, packaged, updates_the_app, a_linux_desktop]
if __name__ == "__main__":
    wanted = sys.argv[2:]
    bad = 0
    for case in CASES:
        if wanted and case.__name__ not in wanted:
            continue
        c, began = run.Case(script=getattr(case, "script", None), plain=getattr(case, "plain", False)), time.time()
        try:
            case(c)
            print("ok   %s (%.0f s)" % (case.__name__, time.time() - began))
        except Exception as e:
            bad += 1
            print("FAIL %s: %s: %s" % (case.__name__, type(e).__name__, str(e)[:1500]))
        finally:
            c.close()
    sys.exit(1 if bad else 0)
