#!/usr/bin/env python3
"""The optional skills: each one says what it is and where it comes from, only names what exists, and its example works.

    python3 tests/skills.py        needs Blood and the packages of the examples in its cache; uses no network

The interface says that these skills have been checked because of this file: `scripts/desktop.sh` runs it, and it has to
pass before any release.
"""
import concurrent.futures, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.realpath(os.path.dirname(os.path.abspath(__file__)) + "/..")
CATALOG = ROOT + "/share/catalog"
BLOOD = os.path.expanduser("~/.blood/bin/blood")
VERSION = "0.0.30"
# What this agent does not have, and a skill written for another one would ask for.
MISSING = r"\b(git|commits?|worktrees?|sub-?agents?|npm|pip|curl|bash|web ?search)\b"
GUIDES = r"topic `(\w+)`|kind `guide`, topics? `(\w+)`"


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def blood(*args, cwd):
    r = subprocess.run([BLOOD, *args], cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300)
    return r.returncode, r.stdout + r.stderr


def front(text):
    head = re.match(r"---\n(.*?)\n---\n", text, re.S)
    assert head, "no front matter"
    return dict(line.split(": ", 1) for line in head[1].split("\n")), text[head.end():]


def check(name, tools, commands, home):
    folder = CATALOG + "/" + name
    about, body = front(read(folder + "/SKILL.md"))
    assert set(about) == {"name", "description", "source", "license"} and all(v.strip() for v in about.values()), about
    assert about["name"] == name and re.fullmatch(r"[a-z][a-z0-9-]{1,40}", name), about
    assert "/" + name not in commands, "it has the name of a command"
    assert about["license"] == "MIT", "its license is not in the package"
    if "Superpowers" in about["source"]:
        assert "Jesse Vincent" in about["source"] and "Jesse Vincent" in read(CATALOG + "/SUPERPOWERS-LICENSE.txt")
    found = re.search(MISSING, about["description"] + body, re.I)
    assert not found, "it names something that this agent does not have: " + found[0]

    fences = re.findall(r"```(\w*)\n(.*?)```", body, re.S)
    words = re.findall(r"`([^`\n]+)`", re.sub(r"```.*?```", "", body, flags=re.S))
    for w in words:
        if re.fullmatch(r"[a-z]+(_[a-z]+)+", w):
            assert w in tools or w in KNOWN, "there is no tool called " + w
    for topic in (a or b for a, b in re.findall(GUIDES, body)):
        code, out = blood("guide", topic, cwd=ROOT)
        assert code == 0, "the guide has no topic " + topic

    example = folder + "/example"
    assert bool(fences) <= os.path.isdir(example), "it shows code without an example"
    if not os.path.isdir(example):
        # Names of the language still have to exist.
        example = CATALOG + "/web-servers/example"
        whole = None
    else:
        whole = read(example + "/main.blood")
        assert set(os.listdir(example)) == {"main.blood", "package.blood"}, os.listdir(example)
        assert 'toolchain: "%s"' % VERSION in read(example + "/package.blood")
        assert "example/main.blood" in body, "it does not say where its example is"
        for language, code in fences:
            assert language == "blood" and code.strip("\n") in whole, "this is not in its example:\n" + code
    work = home + "/" + name
    shutil.copytree(example, work)
    code, out = blood("pkg", "lock", "--offline", cwd=work)
    assert code == 0, out
    if whole is not None:
        for args in (("check",), ("test",)):
            code, out = blood(*args, cwd=work)
            assert code == 0, " ".join(args) + "\n" + out
        # `test` also succeeds when there are none.
        assert re.search(r"passed=[1-9]", out) and "failed=0" in out, out
    for w in words:
        # `std.perf.now_ns()`, `ui.kit.*`, `tui.TestApp`: a package, a dot and a name.
        m = re.match(r"((?:std|ui|tui|terminal|http)(?:[.#][\w#]+)+)(\.\*)?", w)
        if m and m[1] not in ("ui.app", "ui.tokens"):
            code, out = blood("map", "--sig", m[1] + (m[2] or ""), "--limit", "3", cwd=work)
            last = m[1].rsplit(".", 1)[-1]
            assert code == 0 and last in out, "there is no %s\n%s" % (w, out)


# Names with a `_` that are not tools but belong to Blood.
KNOWN = {"get_view", "checked_add", "black_box"}


def main():
    version = blood("--version", cwd=ROOT)[1]
    assert VERSION in version, "these skills were written for Blood %s, and this is %s" % (VERSION, version)
    tools = set(re.findall(r'"function":\{"name":"(\w+)"', read(ROOT + "/src/tools.blood")))
    commands = set(re.findall(r'name: "(/[a-z]+)"|alias: "(/[a-z]+)"', read(ROOT + "/src/screen.blood")))
    commands = {a or b for a, b in commands}
    assert len(tools) == 12 and "/skills" in commands and "/clear" in commands, (tools, commands)
    names = sorted(n for n in os.listdir(CATALOG) if os.path.isdir(CATALOG + "/" + n))
    wanted = sys.argv[1:] or names
    bad = 0
    with tempfile.TemporaryDirectory(prefix="bloodthrall-skills-") as home:
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            jobs = [(n, pool.submit(check, n, tools, commands, home)) for n in wanted]
            for n, job in jobs:
                try:
                    job.result()
                    print("ok  ", n)
                except Exception as e:
                    bad += 1
                    print("FAIL", n, "\n    ", type(e).__name__, str(e)[:1500])
    return bad


if __name__ == "__main__":
    sys.exit(main())
