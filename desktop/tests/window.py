#!/usr/bin/env python3
"""The window against the real engine, in its sandbox, with a made-up OpenRouter, home and Keychain.

    window.py <bloodthrall-desktop> [case...]     SHOTS=<folder> keeps the screenshots

It moves the window with the orders of `src/drive.blood`. macOS only, and it needs a screen.
"""
import glob, json, os, shlex, subprocess, sys, time

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE + "/../../tests")
import run  # noqa: E402
import term  # noqa: E402

WINDOW = os.path.realpath(sys.argv[1])
SHOTS = os.environ.get("SHOTS")


def window(c, launcher, orders, home=None, prefs=None, wait=True):
    home = home or c.dir + "/home"
    os.makedirs(home + "/.config/bloodthrall", exist_ok=True)
    # The engine has the real compiler; the window only looks whether there is one.
    os.makedirs(home + "/.blood/bin", exist_ok=True)
    open(home + "/.blood/bin/blood", "a").close()
    if prefs != "none":
        with open(home + "/.config/bloodthrall/desktop.json", "w") as f:
            json.dump(prefs or {"met": True}, f)
    with open(c.dir + "/orders.txt", "w") as f:
        f.write("\n".join(o.replace("SHOT", SHOTS or c.dir) for o in orders))
    env = {"HOME": home, "PATH": "/usr/bin:/bin", "LANG": "en_US.UTF-8", "BLOODTHRALL_DRIVE": c.dir + "/orders.txt"}
    if launcher:
        env["BLOODTHRALL_BIN"] = launcher
    p = subprocess.Popen([WINDOW], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if not wait:
        return p
    out, _ = p.communicate(timeout=60)
    assert p.returncode == 0 and "gave up" not in out, out
    return out


def engine(c):
    """What `bin/bloodthrall` does, with the folders and the server of the case."""
    cmd, env = term.Term.command(c.work, c.settings, c.api, ["--app"])
    cmd = ["/usr/bin/env", "-i"] + ["%s=%s" % kv for kv in env.items()] + cmd
    path = c.dir + "/launcher"
    with open(path, "w") as f:
        f.write("#!/bin/bash\nif [[ $1 == status ]]; then printf 'folder %s\\naddress x\\nprovider OpenRouter\\nkey saved\\nversion 0.0.0\\n' " + shlex.quote(c.work) + "; exit; fi\n")
        f.write("cd " + shlex.quote(c.work) + "\nexec " + " ".join(shlex.quote(a) for a in cmd) + ' "${@:2}"\n')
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


def builds_a_program(c):
    """Asks, approves, tests, comes back to it from the sidebar."""
    window(c, engine(c), ["idle", "type make a program that greets", "key enter", "asks", "wait 800", "shot SHOT/real-1.png", "key enter",
                          "wait 700", "asks", "wait 800", "shot SHOT/real-2.png", "key cmd+enter", "wait 700", "asks", "wait 800", "key cmd+enter", "idle", "wait 500", "shot SHOT/real-3.png",
                          "key cmd+n", "idle", "wait 300", "click 80 163", "idle", "wait 500", "shot SHOT/real-4.png", "quit"])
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
    window(c, engine(c), ["idle", "key cmd+,", "wait 300", "click 95 271", "wait 300", "shot SHOT/allow-1.png", "click 1051 108", "idle", "wait 300", "shot SHOT/allow-2.png", "key esc", "wait 300",
                          "type make a program that greets", "key enter", "idle", "wait 500", "shot SHOT/allow-3.png", "quit"], prefs={"met": True, "always": "run"})
    with open(c.dir + "/home/.config/bloodthrall/desktop.json") as f:
        assert json.load(f)["always"] == "files,run"
    assert c.read("greeter/main.blood") == run.MAIN and c.read("greeter/greeter_tests.blood") == run.TESTS
    assert not alive(c), alive(c)


permissions.script = run.build_a_program.script


def first_steps(c):
    """The real launcher: the welcome, a theme, and without a key it asks for it, saves it in the Keychain and starts."""
    app, home, cmd = run.made_up_launcher(c)
    os.makedirs(c.dir + "/projects")
    done = subprocess.run(cmd + ["folder", c.dir + "/projects"], env={"HOME": home, "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    window(c, cmd[0], ["wait 1500", "shot SHOT/welcome-1.png", "key enter", "wait 300", "click 870 130", "wait 300", "shot SHOT/welcome-2.png", "key enter", "wait 400", "shot SHOT/first-1.png", "click 500 603", "wait 200", "type sk-or-good-made-up", "wait 200", "shot SHOT/first-2.png", "click 934 603", "wait 1500", "shot SHOT/first-3.png",
                       "click 934 663", "idle", "wait 500", "shot SHOT/first-4.png", "quit"], home=home, prefs="none")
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


def packaged(c):
    """The finished app, if WINDOW is inside one, with its own launcher and a server on this computer."""
    if "/Contents/MacOS/" not in WINDOW:
        return print("     not an app: skipped")
    launcher = os.path.realpath(WINDOW + "/../../Resources/bloodthrall/bin/bloodthrall")
    home = c.dir + "/home"
    os.makedirs(c.dir + "/projects")
    os.makedirs(home)
    for args in (["folder", c.dir + "/projects"], ["provider", c.api]):
        done = subprocess.run([launcher] + args, env={"HOME": home, "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
        assert done.returncode == 0, done.stderr
    p = window(c, "", ["idle", "wait 500", "shot SHOT/app-1.png", "wait 9000", "click 512 458", "wait 900", "shot SHOT/app-3.png", "click 1061 205", "wait 300", "idle", "wait 500", "shot SHOT/app-4.png",
                       "click 80 62", "idle", "wait 300", "type hello", "key enter", "wait 400", "idle", "wait 400", "shot SHOT/app-2.png", "quit"], home=home, wait=False)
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
    out, _ = p.communicate(timeout=40)
    assert p.returncode == 0 and "gave up" not in out, out
    with open(c.log) as f:
        asked = [json.loads(l) for l in f]
    assert asked and all(a["model"] == "gemma:latest" for a in asked), [a["model"] for a in asked]
    assert not alive(c), alive(c)


packaged.plain = True

CASES = [builds_a_program, denies, permissions, first_steps, packaged]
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
