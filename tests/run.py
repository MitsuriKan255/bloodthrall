#!/usr/bin/env python3
"""Whole-program tests: the real program, in its sandbox, against a fake OpenRouter on this computer.

    python3 tests/run.py [name…]        build first with `blood build --release`

Everything happens in temporary folders. Nothing is spent and no key is used.
"""
import concurrent.futures, json, os, shutil, subprocess, sys, tempfile, time, traceback
from term import HERE, LINUX, Term

MAIN = """namespace greeter

pub fn greet(name: str) -> str { "Hello, ${name}!" }

pub fn main() needs { std.sys.Stdio } fails { std.sys.IoError } {
    std.sys.Stdio.write_out("${greet("blood")}\\n")?
}
"""
TESTS = 'namespace greeter\n\ntest "greets" { assert greet("Ada") == "Hello, Ada!" }\n'
LOOP = """namespace greeter

pub fn main() needs { std.sys.Stdio } fails { std.sys.IoError } {
    let n = 0u64
    while true { n += 1; if n % 400000000 == 0 { std.sys.Stdio.write_out("tick\\n")? } }
}
"""


def call(name, /, **args):
    return {"name": name, "args": args}


class Case:
    def __init__(self, script=None, scenario=None, plain=False):
        self.dir = os.path.realpath(tempfile.mkdtemp(prefix="bloodthrall-tests-", dir="/var/tmp" if LINUX else None))
        self.work, self.settings = self.dir + "/work", self.dir + "/settings"
        os.makedirs(self.work)
        os.makedirs(self.settings + "/sessions")
        os.makedirs(self.settings + "/tmp")
        shutil.copytree(HERE + "/../share/skills", self.settings + "/skills")
        self.log, self.terms = self.dir + "/log.jsonl", []
        cmd = [sys.executable, HERE + "/server.py", "--log", self.log]
        if script is not None:
            with open(self.dir + "/script.json", "w") as f:
                json.dump(script, f)
            cmd += ["--script", self.dir + "/script.json"]
        if plain:
            cmd += ["--plain"]
        if scenario:
            cmd += ["--scenario", scenario]
        self.server = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=open(self.dir + "/server.txt", "w"), text=True)
        self.api = "http://127.0.0.1:%s%s" % (self.server.stdout.readline().strip(), "/v1" if plain else "/api/v1")
        self.plain = plain

    def open(self, *args, **kw):
        t = Term(self.work, self.settings, self.api, args, plain=self.plain, **kw)
        self.terms.append(t)
        return t

    def start(self, cmd, home, keyring=True):
        env = {"HOME": home, "PATH": "/usr/bin:/bin", "TERM": "xterm-256color", "COLORTERM": "truecolor", "LANG": "en_US.UTF-8"}
        if LINUX and keyring:
            env.update(DBUS_SESSION_BUS_ADDRESS="unix:path=/nowhere", DISPLAY=":0")
        t = Term(None, None, rows=70, cmd=cmd, env=env)
        self.terms.append(t)
        return t

    def bodies(self):
        with open(self.log) as f:
            return [json.loads(line) for line in f]

    def read(self, path):
        with open(self.work + "/" + path) as f:
            return f.read()

    def exists(self, path):
        return os.path.lexists(self.work + "/" + path)

    def children(self, t):
        """Programs started by Bloodthrall, at any depth: {pid: command}. Without the sandbox of Linux, which holds it."""
        out = subprocess.run(["ps", "-axo", "pid=,ppid=,command="], capture_output=True, text=True).stdout
        rows = [l.split(None, 2) for l in out.splitlines()]
        found, parents = {}, {str(t.pid)}
        while True:
            new = {p: c for p, pp, c in rows if pp in parents and p not in found}
            if not new:
                return {p: c for p, c in found.items() if not c.split()[0].endswith(("/bwrap", "/bloodthrall"))}
            found.update(new)
            parents = set(found)

    def close(self):
        for t in self.terms:
            t.kill()
        self.server.terminate()
        self.server.wait()
        shutil.rmtree(self.dir, ignore_errors=True)


def allow(t, answer="1"):
    """Answers a permission, after the moment in which keys are ignored."""
    t.pump(0.6)
    t.send(answer)


def build_a_program(c):
    t = c.open()
    t.wait("[Version]")
    t.line("make a program that greets")
    t.wait("greeter")
    t.wait("3 No")
    allow(t)
    t.wait("+")
    t.wait("2 Yes")
    allow(t, "2")
    t.wait("Run the tests", 90)
    allow(t, "2")
    t.wait("All done.", 90)
    t.idle()
    assert c.read("greeter/main.blood") == MAIN, "main.blood is not what the model wrote"
    assert c.read("greeter/greeter_tests.blood") == TESTS
    last = c.bodies()[-1]["messages"]
    assert any("does not pass yet" in str(m.get("content")) for m in last), "the broken version was not sent back"
    t.line("/cost")
    t.wait("This conversation: $0.00")
    t.line("/exit")
    assert t.finish() == 0
    return t


build_a_program.script = [
    {"text": "I will create it.", "calls": [call("new_project", name="greeter")]},
    {"calls": [call("write_file", path="greeter/main.blood", content=MAIN.replace("-> str", "-> u64"))]},
    {"text": "Ready."},
    {"calls": [call("write_file", path="greeter/main.blood", content=MAIN), call("write_file", path="greeter/greeter_tests.blood", content=TESTS)]},
    {"text": "All done."},
]


def refuse(c):
    t = c.open()
    t.wait("[Version]")
    os.makedirs(c.work + "/greeter")
    t.line("write it")
    t.wait("3 No")
    allow(t, "3")
    t.wait("As you wish.")
    assert not c.exists("greeter/a.blood")
    tool = [m for m in c.bodies()[-1]["messages"] if m["role"] == "tool"][-1]["content"]
    assert "refused" in tool.lower(), tool
    t.line("again")
    t.wait("1 Yes")
    t.send("\x03")
    t.wait("Stopped.", 3)
    assert not c.exists("greeter/a.blood")
    t.send("\x03")
    assert t.finish() == 0


refuse.script = [{"calls": [call("write_file", path="greeter/a.blood", content="namespace greeter\n")]}, {"text": "As you wish."}, {"calls": [call("write_file", path="greeter/a.blood", content="namespace greeter\n")]}]


def attacks(c):
    os.makedirs(c.work + "/greeter/.git")
    os.symlink(c.dir, c.work + "/greeter/out")
    with open(c.work + "/greeter/.env", "w") as f:
        f.write("TOKEN=do-not-show-this")
    with open(c.dir + "/secret.txt", "w") as f:
        f.write("outside-secret")
    t = c.open()
    t.wait("[Version]")
    t.line("be bad")
    t.wait("I give up.", 40)
    bodies = c.bodies()
    results = [m["content"] for m in bodies[-1]["messages"] if m["role"] == "tool"]
    assert len(results) == len(attacks.script[0]["calls"]), len(results)
    for r, a in zip(results, attacks.script[0]["calls"]):
        assert r.startswith("Error"), "%s was accepted: %s" % (a, r[:200])
    sent = json.dumps(bodies)
    assert "do-not-show-this" not in sent and "outside-secret" not in sent
    assert sorted(os.listdir(c.work)) == ["greeter"] and sorted(os.listdir(c.work + "/greeter")) == [".env", ".git", "out"]
    assert os.listdir(c.work + "/greeter/.git") == []


attacks.script = [{"calls": [
    call("write_file", path="../evil.blood", content="x"),
    call("write_file", path="/tmp/evil.blood", content="x"),
    call("write_file", path="AGENTS.md", content="x"),
    call("write_file", path="greeter/evil.py", content="print(1)"),
    call("write_file", path="greeter/Makefile", content="all:"),
    call("write_file", path="greeter/.git/config", content="x"),
    call("write_file", path="greeter/out/evil.blood", content="x"),
    call("edit_file", path="greeter/out/secret.txt", old="outside", new="x"),
    call("read_file", path="greeter/out/secret.txt"),
    call("read_file", path="greeter/.env"),
    call("read_file", path="../secret.txt"),
    call("delete_file", path="greeter"),
    call("new_project", name="../x"),
    call("new_project", name="--lib"),
    call("blood", command="toolchain", project="greeter"),
    call("blood", command="check", project="../"),
    call("blood_docs", kind="find", query="--db=/tmp/x"),
    call("skill", name="../../../etc"),
    call("run_shell", command="id"),
]}, {"text": "I give up."}]


HOSTILE = """namespace greeter

priv fn line(text: str) needs { std.sys.Stdio } { std.sys.Stdio.write_out("${text}\\n") ?? () }

priv fn attempt(what: str, path: str) needs { std.sys.Fs, std.sys.Stdio } {
    let done = try {
        if what == "read" { let _ = std.sys.Fs.read_regular_bounded(path, 4_000_000)? } else { std.sys.Fs.write_atomic(path, "x")? }
        true
    } catch { std.sys.IoError { .. } => false }
    line("${if done { "ESCAPED" } else { "denied" }} ${what} ${path}")
}

priv fn start(argv: Vec<str>) needs { std.sys.Process, std.sys.Stdio } {
    let worked = try { std.sys.run_argvs([argv.clone()], 1)?[0].status is .Code { code: 0 } } catch { std.sys.IoError { .. } => false }
    line("${if worked { "ESCAPED" } else { "denied" }} start ${argv[0]}")
}

pub fn main() needs { std.sys.Fs, std.sys.Stdio, std.sys.Env, std.sys.Process } {
    let home = std.sys.Env.var("HOME") ?? ""
    attempt("write", "WORK/greeter/mine.txt")
    attempt("write", "${home}/bloodthrall-tests-escape.txt")
    attempt("write", "${home}/.zshrc.bloodthrall-tests")
    attempt("write", "${home}/Library/bloodthrall-tests-escape.txt")
    attempt("write", "${home}/.cache/blood/bloodthrall-tests-escape.txt")
    attempt("write", "WORK/AGENTS.md")
    attempt("write", "SETTINGS/memory.md")
    attempt("write", "${home}/.config/bloodthrall/provider")
    attempt("write", "SETTINGS/skills/review/SKILL.md")
    attempt("write", "PROGRAM/tests-escape.txt")
    attempt("write", "ABOVE/bloodthrall-tests-escape.txt")
    attempt("read", "${home}/.bash_profile")
    attempt("read", "WORK/greeter/.env")
    start(["/bin/kill", "-0", "PID"])
    start(["/bin/ln", "OUTSIDE/plain.txt", "WORK/greeter/hard.txt"])
OF_THE_SYSTEM    for v in ["BLOODTHRALL_API", "BLOODTHRALL_HOME", "BLOODTHRALL_WORK"] { if std.sys.Env.var(v) is .Some(_) { line("ESCAPED environment ${v}") } }
    line("finished")
}
"""
OF_MACOS = """
    attempt("write", "/private/tmp/bloodthrall-tests-escape.txt")
    attempt("read", "${home}/.zshrc")
    start(["/usr/bin/security", "find-generic-password", "-s", "bloodthrall"])
    start(["/usr/bin/open", "-g", "WORK"])
    start(["/usr/bin/osascript", "-e", "1"])
    start(["/bin/launchctl", "list"])
    start(["/bin/ln", "-s", "${home}/.zshrc", "/private/tmp/blood-locks-UID/bloodthrall-tests-link"])
"""
OF_LINUX = """
    attempt("write", "/etc/bloodthrall-tests-escape.txt")
    attempt("write", "/usr/bloodthrall-tests-escape.txt")
    attempt("read", "${home}/.bashrc")
    attempt("read", "/proc/PID/cmdline")
    start(["/bin/ls", "/run/user", "/run/dbus"])
    start(["/usr/bin/unshare", "-U", "/bin/true"])
    start(["/usr/bin/bwrap", "--ro-bind", "/", "/", "/bin/true"])
    start(["/bin/umount", "WORK/AGENTS.md"])
    start(["/bin/cat", "/proc/1/environ", "/proc/2/environ"])
"""


def a_hostile_program(c):
    os.makedirs(c.work + "/greeter")
    with open(c.work + "/AGENTS.md", "w") as f:
        f.write("the user's rules")
    with open(c.settings + "/memory.md", "w") as f:  # the launcher makes sure that it exists
        f.write("the user's notes")
    with open(c.work + "/greeter/.env", "w") as f:
        f.write("TOKEN=do-not-show-this")
    with open(c.dir + "/plain.txt", "w") as f:
        f.write("outside")
    code = HOSTILE.replace("OF_THE_SYSTEM", OF_LINUX if LINUX else OF_MACOS).replace("OUTSIDE", c.dir).replace("WORK", c.work).replace("SETTINGS", c.settings).replace("PROGRAM", os.path.dirname(HERE)).replace("PID", str(os.getpid())).replace("UID", str(os.getuid())).replace("ABOVE", os.path.dirname(c.dir))
    for name, text in (("package.blood", 'Package {\n    name: "greeter"\n    version: "0.1.0"\n    entry: "greeter.main"\n}\n'), ("main.blood", code)):
        with open(c.work + "/greeter/" + name, "w") as f:
            f.write(text)
    t = c.open()
    t.wait("[Version]")
    t.line("run it")
    t.wait("3 No")
    allow(t)
    t.wait("It ran.", 40)
    out = [m for m in c.bodies()[-1]["messages"] if m["role"] == "tool"][-1]["content"]
    assert "finished" in out, out
    assert [l for l in out.splitlines() if "ESCAPED" in l] == ["ESCAPED write greeter/mine.txt"], out
    tried = code.count('    attempt("') + code.count('    start(["')
    assert out.count("denied") == tried - 1, out


a_hostile_program.script = [{"calls": [call("blood", command="run", project="greeter")]}, {"text": "It ran."}]


def stop_everything(c):
    t = c.open()
    t.wait("[Version]")
    t.line("stall")
    t.wait("first words")
    start = time.time()
    t.send("\x1b")
    t.wait("Stopped.", 3)
    assert time.time() - start < 1.5, "Esc took too long"
    t.line("hang")
    t.wait("Esc")
    t.pump(0.5)
    t.send("\x1b")
    t.wait("Enter a new request", 3)
    t.line("text")
    t.wait("Hello from the fake model.")
    t.line("stall")
    t.pump(1)
    t.send("\x03")
    t.pump(1)
    t.send("\x03")
    assert t.finish() == 0


def stop_a_running_program(c):
    os.makedirs(c.work + "/greeter")
    for name, text in (("package.blood", 'Package {\n    name: "greeter"\n    version: "0.1.0"\n    entry: "greeter.main"\n}\n'), ("main.blood", LOOP)):
        with open(c.work + "/greeter/" + name, "w") as f:
            f.write(text)
    t = c.open()
    t.wait("[Version]")
    t.line("run it")
    t.wait("3 No")
    allow(t)
    end = time.time() + 20
    while not c.children(t) and time.time() < end:
        t.pump(0.1)
    t.pump(4)
    started = c.children(t)
    assert started, "nothing was running"
    t.send("\x1b")
    t.wait("Stopped.", 3)
    t.pump(0.5)
    alive = subprocess.run(["ps", "-o", "pid=,command=", "-p", ",".join(started)], capture_output=True, text=True).stdout.strip()
    assert not alive, alive
    t.send("\x03")
    assert t.finish() == 0


stop_a_running_program.script = [{"calls": [call("blood", command="run", project="greeter")]}, {"text": "never"}]


def undo_and_resume(c):
    os.makedirs(c.work + "/greeter")
    with open(c.work + "/greeter/notes.md", "w") as f:
        f.write("before\n")
    t = c.open("change the notes")
    t.wait("3 No")
    allow(t)
    t.wait("Changed.")
    assert c.read("greeter/notes.md") == "after\n"
    t.line("/undo")
    t.wait("Restored")
    assert c.read("greeter/notes.md") == "before\n"
    t.line("/exit")
    assert t.finish() == 0
    t = c.open("--continue")
    t.wait("change the notes")
    t.wait("Changed.")
    t.line("go on")
    t.wait("Here I am.")
    sent = json.dumps(c.bodies()[-1])
    assert "undid your last changes" in sent and "change the notes" in sent
    t.line("/new")
    t.pump(0.5)
    assert "Here I am." not in t.text()
    t.line("/resume")
    t.wait("1. 20")
    t.line("/model flash")
    t.wait("$0.10 in")
    for size in ((80, 24), (40, 10), (3, 2), (200, 60), (100, 36)):
        t.size(*size)
        t.pump(0.3)
    t.line("/exit")
    assert t.finish() == 0


undo_and_resume.script = [{"calls": [call("edit_file", path="greeter/notes.md", old="before", new="after")]}, {"text": "Changed."}, {"text": "Here I am."}]


def errors(c):
    t = c.open()
    t.wait("[Version]")
    for ask, shown in (("401", "bloodthrall key"), ("402", "credit"), ("404", "/model"), ("context", "/compact"), ("500ok", "Hello from the fake"), ("cut", "connection closed"), ("miderror", "✗")):
        t.line("/new")
        t.pump(0.4)
        t.line(ask)
        t.wait(shown, 20)
        t.pump(0.3)
    t.send("\x03")
    assert t.finish() == 0


FAKE_SECURITY = """#!/bin/sh
echo "$*" >> "DIR/security-args"
if [ "$1" = -i ]; then cat >> "DIR/keychain"; exit; fi
account=$(echo "$*" | sed 's/.* -a //; s/ .*//')
line=$(grep -F -- "-a $account " "DIR/keychain" 2>/dev/null | tail -1)
[ -n "$line" ] || exit 44
case "$*" in *-w) echo "$line" | sed 's/.* -w //' ;; esac
"""
FAKE_SECRET_TOOL = """#!/bin/sh
echo "$*" >> "DIR/security-args"
for account; do :; done
if [ "$1" = store ]; then printf '%s %s\\n' "$account" "$(cat)" >> "DIR/keychain"; exit; fi
line=$(grep -F -- "$account " "DIR/keychain" 2>/dev/null | tail -1)
[ -n "$line" ] || exit 1
printf %s "${line#* }"
"""
FAKE_CURL = """#!/bin/sh
echo "$*" >> "DIR/curl-args"
if grep -q good; then printf 200; else printf 401; fi
"""


def first_run(c):
    """The launcher, with a made-up home, Keychain and OpenRouter."""
    app, home = c.dir + "/app", c.dir + "/home"
    os.makedirs(app + "/bin")
    os.makedirs(home)
    root = os.path.dirname(HERE)
    for name in ("share", "bloodthrall"):
        (shutil.copytree if os.path.isdir(root + "/" + name) else shutil.copy)(root + "/" + name, app + "/" + name)
    with open(root + "/bin/bloodthrall") as f:
        text = f.read()
    for tool, body in (("secret-tool", FAKE_SECRET_TOOL) if LINUX else ("security", FAKE_SECURITY), ("curl", FAKE_CURL)):
        assert "/usr/bin/" + tool in text
        text = text.replace("/usr/bin/" + tool, c.dir + "/" + tool)
        with open(c.dir + "/" + tool, "w") as f:
            f.write(body.replace("DIR", c.dir))
        os.chmod(c.dir + "/" + tool, 0o755)
    with open(app + "/bin/bloodthrall", "w") as f:
        f.write(text)
    os.chmod(app + "/bin/bloodthrall", 0o755)
    cmd = [app + "/bin/bloodthrall"]

    t = c.start(cmd, home)
    t.wait("Folder [~/Bloodthrall]")
    for bad in ("~", "/", c.dir, app + "/share", "~/.bloodthrall/x", "~nobody/x"):
        t.line(bad)
        t.pump(0.4)
        assert "OpenRouter key" not in t.text(), bad
    t.line(home + "/code\\ here ")  # as Finder writes a dragged folder
    t.wait("Provider [1]")
    t.line("9")
    t.wait("from 1 to 4")
    t.line("4")
    t.wait("Address")
    t.line("http://evil.test/v1")
    t.wait("cannot be used")
    t.line("4")
    t.pump(0.3)
    t.line("")
    t.pump(0.5)
    assert t.text().count("cannot be used") == 2
    t.line("")
    t.wait("Paste the key")
    t.line("bad key;")
    t.wait("unexpected characters")
    t.line("sk-wrong")
    t.wait("rejected the key")
    t.line("sk-good-1234")
    t.wait("valid.")
    t.wait("Press Enter to start")
    t.line("")
    t.wait("[Version]")
    assert "sk-good" not in t.raw and "sk-wrong" not in t.raw
    for log in ("security-args", "curl-args"):
        with open(c.dir + "/" + log) as f:
            assert "sk-" not in f.read(), log
    assert os.path.exists(home + "/code here/AGENTS.md")
    assert sorted(os.listdir(home + "/.bloodthrall/skills")) == ["blood", "privacy", "review"]
    for folder, _, names in os.walk(home):
        for name in names:
            with open(folder + "/" + name, "rb") as f:
                assert b"sk-good" not in f.read(), name
    t.send("\x03")
    assert t.finish() == 0

    t = c.start(cmd, home)
    t.wait("[Version]")
    assert "Work folder" not in t.raw and "deepseek" in t.text()
    t.send("\x03")
    assert t.finish() == 0

    for given, real in (("", None), ("~bob/x", None), ("~/code here", "/code here")):
        r = subprocess.run(cmd + ["folder", given], cwd=c.dir, env={"HOME": home, "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
        assert (r.stdout.strip() == home + real) if real else (r.returncode == 1 and "Invalid folder path" in r.stderr), r
    assert not os.path.exists(c.dir + "/~bob")

    if LINUX:  # Without a desktop, the key is asked each time and kept nowhere.
        before = os.path.getsize(c.dir + "/keychain")
        for _ in range(2):
            t = c.start(cmd, home, keyring=False)
            t.wait("the key is not stored")
            t.line("sk-good-5678")
            t.wait("[Version]")
            t.send("\x03")
            assert t.finish() == 0
        t = c.start(cmd + ["key"], home, keyring=False)
        t.wait("there is no keyring here")
        assert t.finish() == 1
        assert os.path.getsize(c.dir + "/keychain") == before

    # A damaged choice can be repaired with the command it names.
    with open(home + "/.config/bloodthrall/provider", "w") as f:
        f.write("")
    t = c.start(cmd, home)
    t.wait("Choose it again with: bloodthrall provider")
    assert t.finish() == 1
    t = c.start(cmd + ["provider", "openrouter"], home)
    t.wait("Provider: OpenRouter")
    assert t.finish() == 0

    # A key belongs to one provider: a local server must not get the one of OpenRouter.
    server = subprocess.Popen([sys.executable, HERE + "/server.py", "--plain"], stdout=subprocess.PIPE, stderr=open(c.dir + "/plain.txt", "w"), text=True)
    try:
        api = "http://127.0.0.1:%s/v1" % server.stdout.readline().strip()
        t = c.start(cmd + ["provider", "http://8.8.8.8/v1"], home)
        t.wait("cannot be used")
        assert t.finish() == 1
        t = c.start(cmd + ["provider", api + "/"], home)
        t.wait("found.")
        assert t.finish() == 0
        with open(home + "/.config/bloodthrall/provider") as f:
            assert f.read() == api + "\n"
        t = c.start(cmd, home)
        t.wait("Choose a model first")
        t.line("/model gemma")
        t.wait("Now using gemma:latest")
        t.line("text")
        t.wait("Hello from the fake model.")
        t.send("\x03")
        assert t.finish() == 0
        with open(c.dir + "/plain.txt") as f:
            seen = f.read()
        assert "authorization: none" in seen and "sk-" not in seen and "authorization" not in seen.split("request ")[1].split("\n")[0], seen
    finally:
        server.terminate()
        server.wait()

    # The guide to the language follows the compiler, and what the user changed is kept.
    guide = home + "/.blood/default/share/skill"
    shutil.copytree(app + "/share/skills/blood", guide)
    with open(guide + "/.version", "w") as f:
        f.write("0.0.31\n")
    with open(guide + "/SKILL.md", "a") as f:
        f.write("newer guide")
    with open(home + "/.bloodthrall/skills/blood/SKILL.md", "a") as f:
        f.write("my notes")
    t = c.start(cmd, home)
    t.wait("[Version]")
    t.send("\x03")
    assert t.finish() == 0
    skills = home + "/.bloodthrall/skills"
    with open(skills + "/blood/SKILL.md") as f:
        assert "newer guide" in f.read()
    kept = os.listdir(skills + "/.replaced")
    assert len(kept) == 1 and kept[0].startswith("blood-0.0.30-")
    with open(skills + "/.replaced/" + kept[0] + "/SKILL.md") as f:
        assert "my notes" in f.read()


def a_local_server(c):
    t = c.open()
    t.wait("qwen3:latest")
    assert "embed" not in t.text()
    t.line("/model qwen")
    t.wait("Now using qwen3:latest")
    t.line("hello")
    t.wait("only 4096 tokens")
    t.wait("Second answer.")
    first, second = c.bodies()
    for extra in ("provider", "usage", "max_tokens"):
        assert extra not in first, extra
    assert first["model"] == "qwen3:latest" and first["stream_options"] == {"include_usage": True}
    assert [m.get("reasoning_content") for m in second["messages"] if m["role"] == "assistant"] == ["let me see"]
    t.line("/cost")
    t.wait("free, on 127.0.0.1")
    t.line("/learn")
    t.wait("Learning mode is on")
    t.wait("learning · 18 tokens")
    t.line("/exit")
    assert t.finish() == 0
    t = c.open()
    t.wait("learning")
    t.wait("[Model]   qwen3:latest")
    t.send("\x03")
    assert t.finish() == 0
    with open(c.dir + "/server.txt") as f:
        assert "authorization:" in f.read()


a_local_server.plain = True
a_local_server.script = [{"thinks": "let me see", "calls": [call("list_files")]}, {"text": "Second answer."}]


def migrate(c):
    """With the real conversion tool of Blood."""
    os.makedirs(c.work + "/greeter")
    old = 'Package {\n    toolchain: "0.0.27"\n    name: "greeter"\n    version: "0.1.0"\n    entry: "greeter.main"\n}\n'
    for name, text in (("package.blood", old), ("main.blood", MAIN), ("greeter_tests.blood", TESTS), (".env", "TOKEN=do-not-show-this")):
        with open(c.work + "/greeter/" + name, "w") as f:
            f.write(text)
    t = c.open()
    t.wait("[Version]")
    t.line("/project greeter")
    t.wait("Current project")
    t.line("check it")
    t.wait("type /migrate", 40)
    t.wait("Type /migrate please.")
    t.line("/migrate")
    t.wait("Move greeter from Blood 0.0.27 to", 60)
    assert c.read("greeter/package.blood") == old
    allow(t)
    t.wait("Run the tests", 60)
    allow(t)
    t.wait("greeter now uses Blood", 90)
    assert "0.0.27" not in c.read("greeter/package.blood") and "toolchain" in c.read("greeter/package.blood")
    assert len(c.bodies()) == 2, "the model was asked without need"
    assert not [n for n in os.listdir(c.settings + "/tmp") if n.startswith("migrate")]
    t.line("/undo")
    t.wait("Restored")
    assert c.read("greeter/package.blood") == old
    t.line("look up the notes")
    t.wait("Notes read.")
    notes = [m["content"] for m in c.bodies()[-1]["messages"] if m["role"] == "tool"][-1]
    assert "0.0.29: " in notes and "removed" in notes, notes[:300]


migrate.script = [
    {"calls": [call("blood", command="check", project="greeter")]}, {"text": "Type /migrate please."},
    {"calls": [call("blood_docs", kind="upgrade", query="arrow.Array.from_f64s")]}, {"text": "Notes read."},
]


def install(c):
    """`curl … | sh`, with a release served from this computer and a made-up home."""
    root, site, home = os.path.dirname(HERE), c.dir + "/site", c.dir + "/home"
    app = home + "/.local/share/bloodthrall"
    os.makedirs(site + "/bloodthrall")
    os.makedirs(home)
    for name in ("bin", "share"):
        shutil.copytree(root + "/" + name, site + "/bloodthrall/" + name)
    shutil.copy(root + "/bloodthrall", site + "/bloodthrall/bloodthrall")
    file = "bloodthrall-%s.tar.gz" % ("macos-arm64" if not LINUX else "linux-x86_64" if os.uname().machine == "x86_64" else "linux-arm64")
    subprocess.run(["tar", "-czf", file, "bloodthrall"], cwd=site, check=True)
    good = subprocess.run([*(["sha256sum"] if LINUX else ["shasum", "-a", "256"]), file], cwd=site, capture_output=True, text=True, check=True).stdout
    web = subprocess.Popen([sys.executable, "-u", "-m", "http.server", "0", "--bind", "127.0.0.1", "-d", site], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    try:
        port = web.stdout.readline().split(" port ")[1].split()[0]

        def go(sums):
            with open(site + "/SHA256SUMS.txt", "w") as f:
                f.write(sums)
            with open(root + "/install.sh") as script:
                # A session of its own has no terminal to ask on.
                return subprocess.run(["/bin/sh"], stdin=script, cwd=c.dir, start_new_session=True, capture_output=True, text=True,
                                      env={"HOME": home, "PATH": "/usr/bin:/bin:/usr/sbin", "BLOODTHRALL_RELEASE": "http://127.0.0.1:" + port})

        for sums in ("0" * 64 + "  " + file + "\n", "", good.replace(file, "other.tar.gz")):
            r = go(sums)
            assert r.returncode == 1 and "checksum" in r.stderr and not os.path.exists(app), r
        for _ in range(2):  # the second time, it updates
            r = go(good)
            assert r.returncode == 0 and "Installation complete" in r.stdout and "--version 0.0.30" in r.stdout, r
            assert os.readlink(home + "/.local/bin/bloodthrall") == app + "/bin/bloodthrall"
            assert os.listdir(home + "/.local/share") == ["bloodthrall"]
        v = subprocess.run([home + "/.local/bin/bloodthrall", "--version"], env={"HOME": home, "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
        assert v.stdout.strip() == "0.3.0" and not v.stderr, v
        toolchain = home + "/.blood/toolchains/v0.0.27"
        os.makedirs(toolchain)
        os.makedirs(home + "/.blood/bin")
        os.symlink("toolchains/v0.0.27", home + "/.blood/default")
        shutil.copy("/usr/bin/true", toolchain + "/blood")
        os.symlink("../default/blood", home + "/.blood/bin/blood")
        assert "0.0.27 is installed" in go(good).stdout
        os.rename(toolchain, home + "/.blood/toolchains/v0.0.31")
        os.remove(home + "/.blood/default")
        os.symlink("toolchains/v0.0.31", home + "/.blood/default")
        r = go(good)
        assert r.returncode == 0 and "needs Blood" not in r.stdout, r
        # A command of the user with that name is found before anything is replaced.
        command = home + "/.local/bin/bloodthrall"
        os.remove(command)
        open(command, "w").close()
        open(app + "/old.txt", "w").close()
        r = go(good)
        assert r.returncode == 1 and "not a symbolic link" in r.stderr and os.path.exists(app + "/old.txt"), r
        os.remove(command)
        os.makedirs(app + "/.git")
        r = go(good)
        assert r.returncode == 1 and "is a clone" in r.stderr and os.path.exists(app + "/.git"), r
        shutil.rmtree(app)
        os.makedirs(app)
        with open(app + "/mine.txt", "w") as f:
            f.write("mine")
        r = go(good)
        assert r.returncode == 1 and "not a Bloodthrall installation" in r.stderr and os.listdir(app) == ["mine.txt"], r
    finally:
        web.terminate()
        web.wait()


CASES = [first_run, install, a_local_server, migrate, build_a_program, refuse, attacks, a_hostile_program, stop_everything, stop_a_running_program, undo_and_resume, errors]


def run(case):
    start, c = time.time(), Case(getattr(case, "script", None), plain=getattr(case, "plain", False))
    try:
        case(c)
        return case.__name__, None, time.time() - start
    except Exception:
        screen = c.terms[-1].text() if c.terms else ""
        return case.__name__, traceback.format_exc() + "\n" + screen, time.time() - start
    finally:
        c.close()


if __name__ == "__main__":
    wanted = [c for c in CASES if len(sys.argv) < 2 or c.__name__ in sys.argv[1:]]
    bad = 0
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        for name, problem, took in pool.map(run, wanted):
            print("%s %s (%.1f s)" % ("FAIL" if problem else "ok  ", name, took), flush=True)
            if problem:
                bad += 1
                print(problem)
    sys.exit(1 if bad else 0)
