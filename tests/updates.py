"""Updates: releases served from this computer and signed with a key that is made for the occasion."""
import hashlib, http.server, os, shutil, subprocess, sys, threading, time
from term import HERE, LINUX, Term

ROOT = os.path.dirname(HERE)
FILE = "bloodthrall-%s.tar.gz" % ("macos-arm64" if not LINUX else "linux-x86_64" if os.uname().machine == "x86_64" else "linux-arm64")
OPENSSL = "/usr/bin/openssl"
# In the place of the program, one that says another version.
SAYS = '#!/bin/sh\n[ "$1" != --version ] || { echo %s; exit; }\nexec "${0%%/*}/real" "$@"\n'


class Site(http.server.ThreadingHTTPServer):
    """A folder in the place of GitHub. It notes down what is asked for, and can be slow or silent."""
    def __init__(self, folder):
        os.makedirs(folder, exist_ok=True)
        self.folder, self.asked, self.slow, self.down = folder, [], False, False
        super().__init__(("127.0.0.1", 0), Answer)
        threading.Thread(target=self.serve_forever, daemon=True).start()
        self.address = "http://127.0.0.1:%d" % self.server_address[1]


class Answer(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        s, name = self.server, self.path.strip("/")
        s.asked.append((name, dict(self.headers)))
        path = s.folder + "/" + name
        if s.down or "/" in name or not os.path.isfile(path):
            return self.send_error(404)
        with open(path, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        try:
            if s.slow and name.endswith((".gz", ".dmg")):
                for at in range(0, len(data), len(data) // 40 + 1):
                    self.wfile.write(data[at:at + len(data) // 40 + 1])
                    time.sleep(0.15)
            else:
                self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def log_message(self, *args):
        pass


def make_key(path):
    """A pair of keys without a password. Returns the public half, as `install.sh` has it."""
    subprocess.run([OPENSSL, "genpkey", "-algorithm", "EC", "-pkeyopt", "ec_paramgen_curve:P-256", "-pkeyopt", "ec_param_enc:named_curve", "-out", path], check=True, capture_output=True)
    text = subprocess.run([OPENSSL, "pkey", "-in", path, "-pubout"], check=True, capture_output=True, text=True).stdout
    return "".join(text.splitlines()[1:-1])


def sign(folder, key):
    subprocess.run([OPENSSL, "dgst", "-sha256", "-sign", key, "-out", folder + "/SHA256SUMS.txt.sig", folder + "/SHA256SUMS.txt"], check=True)


def write_list(folder, key, version, blood="0.0.30", files=None):
    """What `scripts/sign.sh` writes, with anything in it."""
    text = "# Bloodthrall %s\n# Blood %s\n" % (version, blood)
    for name in files or sorted(n for n in os.listdir(folder) if n.startswith(("bloodthrall-", "NOTES"))):
        with open(folder + "/" + name, "rb") as f:
            data = f.read()
        text += "# Size %s %d\n%s  %s\n" % (name, len(data), hashlib.sha256(data).hexdigest(), name)
    with open(folder + "/SHA256SUMS.txt", "w") as f:
        f.write(text)
    sign(folder, key)


def with_key(path, public):
    """Puts the public half of a key in this copy of `install.sh`."""
    with open(path) as f:
        text = f.read()
    lines = [l for l in text.splitlines() if l.startswith("release_key=")]
    assert len(lines) == 1, lines
    with open(path, "w") as f:
        f.write(text.replace(lines[0], "release_key=" + public))


def installer(public=""):
    """`install.sh`, as it arrives from the website, with this key or without any."""
    with open(ROOT + "/install.sh") as f:
        lines = f.read().split("\n")
    return "\n".join("release_key=" + public if l.startswith("release_key=") else l for l in lines)


def copy_program(to, public, version=None):
    """What goes inside a release, with this key and, if it is given, as if it were of this version."""
    os.makedirs(to)
    for name in ("bin", "share"):
        shutil.copytree(ROOT + "/" + name, to + "/" + name)
    for name in ("install.sh", "bloodthrall"):
        shutil.copy(ROOT + "/" + name, to + "/" + name)
    with_key(to + "/install.sh", public)
    if version:
        os.rename(to + "/bloodthrall", to + "/real")
        with open(to + "/bloodthrall", "w") as f:
            f.write(SAYS % version)
        os.chmod(to + "/bloodthrall", 0o755)


def updates(c):
    """`bloodthrall update`: only a later version that the author signed, and never in the place of something else."""
    home, folder = c.dir + "/home", c.dir + "/site"
    share, config = home + "/.local/share", home + "/.config/bloodthrall/updates"
    app, key = share + "/bloodthrall", c.dir + "/key.pem"
    site = Site(folder)
    public = make_key(key)
    with open(ROOT + "/src/types.blood") as f:
        now = f.read().split('VERSION: str = "')[1].split('"')[0]
    copy_program(app, public)
    os.makedirs(home + "/.local/bin")
    os.symlink(app + "/bin/bloodthrall", home + "/.local/bin/bloodthrall")
    os.makedirs(home + "/.blood/toolchains/v0.0.30")
    os.symlink("toolchains/v0.0.30", home + "/.blood/default")
    env = {"HOME": home, "PATH": "/usr/bin:/bin", "TERM": "xterm-256color", "LANG": "en_US.UTF-8", "BLOODTHRALL_RELEASE": site.address}
    command = home + "/.local/bin/bloodthrall"

    def publish(version, says=None, notes="- Something new.\n", **more):
        shutil.rmtree(folder)
        copy_program(folder + "/bloodthrall", public, says or version)
        subprocess.run(["tar", "-czf", FILE, "bloodthrall"], cwd=folder, check=True)
        with open(folder + "/NOTES.txt", "wb") as f:
            f.write(notes if isinstance(notes, bytes) else notes.encode())
        write_list(folder, key, version, **more)

    def run(*args, code=0, given="", **more):
        r = subprocess.run([command, *args], input=given, cwd=c.dir, env={**env, **more}, capture_output=True, text=True, timeout=60)
        assert r.returncode == code, r
        return r.stdout + r.stderr

    def told(text):
        lines = [l.split(" ", 2) for l in text.splitlines() if l.startswith("update ")]
        return {l[1]: l[2] if len(l) > 2 else "" for l in lines}

    def untouched():
        """Everything is as it was, and nothing is left behind."""
        assert sorted(os.listdir(share)) == ["bloodthrall"], os.listdir(share)
        assert run("--version").strip() == now
        assert [n for n in os.listdir(config) if n.startswith("look.")] == [] if os.path.exists(config) else True

    def refused(why, version="9.9.9"):
        """Neither looked for nor installed. The download goes straight to what the window does, with its input open."""
        assert why in run("update", "check", code=1), why
        assert not told(run("status")).get("latest"), why
        assert why in get(version, 1), why
        untouched()

    def get(version, code=0, cut=None):
        p = subprocess.Popen([command, "update", "get", version], env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if cut:
            for line in p.stdout:
                if line.startswith("progress ") and int(line.split()[1]) >= cut:
                    break
            p.stdin.close()
            p.stdin = None
            started = time.time()
            p.wait(timeout=10)
            assert time.time() - started < 3, "cancelling took too long"
        # Its input stays open meanwhile, because closing it cancels.
        out, err = p.stdout.read(), p.stderr.read()
        p.wait(timeout=60)
        if p.stdin:
            p.stdin.close()
        assert p.returncode == code, (p.returncode, out, err)
        return out + err

    # While there is no key, nothing is even asked for.
    publish("9.9.9")
    with_key(app + "/install.sh", "")
    assert told(run("status"))["can"] == "unsigned"
    assert "no key" in run("update", "check", code=1) and "no key" in run("update", "get", "9.9.9", code=1) and "no key" in run("update", code=1)
    assert site.asked == []
    with_key(app + "/install.sh", public)
    untouched()

    first = told(run("status"))
    assert first["can"] == "yes" and first["automatic"] == "on" and "latest" not in first and "checked" not in first, first
    found = told(run("update", "check"))
    assert found["latest"] == "9.9.9" and found["note"] == "- Something new." and "needs" not in found and 0 <= int(found["checked"]) < 60, found
    # Three files, and nothing of the user in the questions.
    assert [n for n, _ in site.asked] == ["SHA256SUMS.txt", "SHA256SUMS.txt.sig", "NOTES.txt"], site.asked
    assert all(set(h) <= {"Host", "User-Agent", "Accept"} and h["User-Agent"].startswith("curl/") for _, h in site.asked), site.asked

    # What a release says of itself is only plain text, and little.
    publish("9.9.9", notes=b"One\x1b[31m red\x1b]0;title\x07\r\x00 \xc2\x9b2J \xe2\x80\xae evil\n" + b"update automatic off\nlong " + b"x" * 5000 + b"\n" + b"more\n" * 500)
    said = run("update", "check")
    notes = [l[12:] for l in said.splitlines() if l.startswith("update note ")]
    assert all(c == "\n" or " " <= c <= "~" for c in said) and notes[0] == "One[31m red]0;title 2J  evil" and notes[1] == "update automatic off" and len(notes) < 62 and max(map(len, notes)) <= 400, notes
    assert told(run("status"))["automatic"] == "on"

    # Another Blood.
    publish("9.9.9", blood="0.0.31")
    assert told(run("update", "check"))["needs"] == "0.0.31"
    os.remove(config + "/latest")

    def change(name, data):
        with open(folder + "/" + name, "wb") as f:
            f.write(data)

    def read(name):
        with open(folder + "/" + name, "rb") as f:
            return f.read()

    # A list that somebody else wrote, or that was changed.
    publish("9.9.9")
    good, other = read("SHA256SUMS.txt"), c.dir + "/other.pem"
    make_key(other)
    sign(folder, other)
    refused("not signed by the author")
    change("SHA256SUMS.txt.sig", b"")
    refused("not signed by the author")
    os.remove(folder + "/SHA256SUMS.txt.sig")
    refused("could not be downloaded")
    sign(folder, key)
    change("SHA256SUMS.txt", good.replace(b"9.9.9", b"9.9.8"))
    refused("not signed by the author")
    change("SHA256SUMS.txt", good + b"#" * 70000)
    refused("could not be downloaded")
    site.down = True
    refused("could not be downloaded")
    site.down = False

    # A file that is not the one in the list.
    publish("9.9.9")
    change(FILE, read(FILE)[:-1] + b"x")
    assert "checksum" in get("9.9.9", 1)
    change(FILE, read(FILE) * 3)
    assert "could not be downloaded" in get("9.9.9", 1)
    change("NOTES.txt", b"- Another thing.\n")
    assert "checksum" in run("update", "check", code=1)
    untouched()
    # Without openssl there is no way to know.
    with open(app + "/install.sh") as f:
        text = f.read()
    with open(app + "/install.sh", "w") as f:
        f.write(text.replace(OPENSSL, "/usr/bin/no-openssl"))
    publish("9.9.9")
    refused("openssl is missing")
    with open(app + "/install.sh", "w") as f:
        f.write(text)

    # The same version and an older one, well signed.
    for old in (now, "0.0.1"):
        publish(old)
        seen = told(run("update", "check"))
        assert "latest" not in seen and "note" not in seen, seen
        assert "is not newer" in get(old, 1)
        # Nor if they are asked for with another name.
        assert "is not version 9.9.9" in get("9.9.9", 1)
        untouched()
    publish("9.9.9", says="0.0.1")
    assert "is not version 9.9.9" in get("9.9.9", 1)
    for bad in ("", "x", "9.9", "9.9.9 ", "../9.9.9", "-9.9.9", "9.9.9.9", "09.9.9", "9.9.999999", "9.9.9\n9.9.9"):
        assert "is not newer" in get(bad, 1), bad
    untouched()
    for bad in ("9.9", "9.9.9 x", "9.9.9/..", "99999999.0.0"):
        publish(bad, says="9.9.9")
        assert "does not say its version" in run("update", "check", code=1), bad

    # Cancelled halfway.
    publish("9.9.9")
    site.slow = True
    get("9.9.9", 1, cut=10)
    time.sleep(0.5)
    untouched()
    site.slow = False

    # A clone of the repository, and a folder of somebody else.
    run("update", "check")
    os.makedirs(app + "/.git")
    assert told(run("status"))["can"] == "clone" and "git pull" in run("update", code=1) and "git pull" in run("update", "get", "9.9.9", code=1)
    os.rmdir(app + "/.git")
    os.chmod(share, 0o555)
    try:
        if os.getuid():
            assert told(run("status"))["can"] == "locked" and "no permission" in run("update", code=1) and "no permission" in run("update", "get", "9.9.9", code=1)
    finally:
        os.chmod(share, 0o755)
    untouched()

    # Only the window restarts, and only with something ready.
    assert "only the window" in run("update", "restart", code=1)
    for bad in (["automatic"], ["automatic", "maybe"], ["x"]):
        run("update", *bad, code=1)
    assert "off" in run("update", "automatic", "off") and told(run("status"))["automatic"] == "off"
    run("update", "automatic", "on")

    # In the terminal, with an answer.
    def terminal():
        t = Term(None, None, rows=50, cmd=[command, "update"], env=env)
        c.terms.append(t)
        return t

    assert "type this in a terminal" in run("update", code=1)
    busy = subprocess.Popen([app + "/bloodthrall", "90"], executable="/bin/sleep")
    try:
        t = terminal()
        assert t.finish(20) == 1 and "close the other conversations" in t.text(), t.text()
    finally:
        busy.kill()
        busy.wait()
    t = terminal()
    t.wait("Install it?")
    assert "9.9.9 is available" in t.text() and "- Something new." in t.text()
    t.line("n")
    assert t.finish() == 0 and "Nothing was installed" in t.text()
    untouched()
    t = terminal()
    t.wait("Install it?")
    t.line("")
    assert t.finish(30) == 0 and "Bloodthrall 9.9.9 is installed" in t.text(), t.text()
    assert run("--version").strip() == "9.9.9" and os.listdir(share) == ["bloodthrall"] and os.readlink(command) == app + "/bin/bloodthrall"
    assert "latest" not in told(run("status"))
    t = terminal()
    assert t.finish(20) == 0 and "It is the latest version" in t.text(), t.text()
    site.shutdown()


def signing(c):
    """`scripts/sign.sh`, with a repository and a key that are made up."""
    root, folder, key = c.dir + "/root", c.dir + "/release", c.dir + "/keys/key.pem"
    os.makedirs(root + "/scripts")
    os.makedirs(folder)
    shutil.copy(ROOT + "/scripts/sign.sh", root + "/scripts/sign.sh")
    shutil.copy(ROOT + "/install.sh", root + "/install.sh")
    with_key(root + "/install.sh", "")
    with open(root + "/package.blood", "w") as f:
        f.write('Package {\n    name: "bloodthrall"\n    version: "9.9.9"\n}\n')
    env = {"HOME": c.dir, "PATH": "/usr/bin:/bin", "TERM": "dumb", "BLOODTHRALL_SIGNING_KEY": key}

    def go(notes="Bloodthrall 9.9.9\n\n- New.\n", code=0):
        with open(root + "/NOTES.txt", "w") as f:
            f.write(notes)
        r = subprocess.run(["/bin/sh", root + "/scripts/sign.sh", folder], env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
        assert r.returncode == code, r
        return r.stdout + r.stderr

    with open(folder + "/" + FILE, "w") as f:
        f.write("a program")
    assert "Not signed" in go() and not os.path.exists(folder + "/SHA256SUMS.txt.sig")
    with open(folder + "/SHA256SUMS.txt") as f:
        text = f.read()
    assert text.startswith("# Bloodthrall 9.9.9\n# Blood 0.0.30\n# Size %s 9\n" % FILE) and text.count("  ") == 2, text
    for bad, why in (("Bloodthrall 9.9.8\n\n- New.\n", "first line"), ("Bloodthrall 9.9.9\n\n\x1b[31m\n", "ASCII"), ("Bloodthrall 9.9.9\n\n" + "x" * 401 + "\n", "too long")):
        assert why in go(bad, 1)

    # The key, with its password typed twice and once more to read it.
    t = Term(None, None, cols=200, cmd=["/bin/sh", root + "/scripts/sign.sh", "key"], env=env)
    c.terms.append(t)
    for n in range(3):
        for _ in range(100):
            t.pump(0.05)
            if t.text().count("pass phrase") > n:
                break
        t.line("made-up password")
    assert t.finish(20) == 0, t.text()
    public = t.text().split("release_key=")[1].split()[0]
    with open(key) as f:
        assert f.read().startswith("-----BEGIN ENCRYPTED PRIVATE KEY-----")
    assert os.stat(key).st_mode & 0o077 == 0 and len(public) == 124 and "password" not in t.text().split("release_key=")[1], public
    again = subprocess.run(["/bin/sh", root + "/scripts/sign.sh", "key"], env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    assert again.returncode == 1 and "already exists" in again.stderr, again

    # With a key without password, what it signs is what `install.sh` accepts.
    env["BLOODTHRALL_SIGNING_KEY"] = c.dir + "/plain.pem"
    with_key(root + "/install.sh", make_key(c.dir + "/plain.pem"))
    assert "is signed" in go()
    site = Site(folder)
    look = subprocess.run(["/bin/sh", root + "/install.sh", "--look", c.dir], env={**env, "BLOODTHRALL_RELEASE": site.address}, capture_output=True, text=True)
    assert look.returncode == 0 and look.stdout == "latest 9.9.9\nneeds 0.0.30\nnote - New.\n", look
    site.shutdown()
    # One that does not match the public half signs nothing.
    with_key(root + "/install.sh", public)
    assert "not the one" in go(code=1) and not os.path.exists(folder + "/SHA256SUMS.txt.sig")


def restart(c):
    """The end of an update of the window: once it has closed, the new version takes its place, or the old one stays and says why."""
    home, apps, opened = c.dir + "/home", c.dir + "/Apps", c.dir + "/opened"
    name, inside, window = ("Bloodthrall.app", "/Contents/Resources/bloodthrall", "/Contents/MacOS/Bloodthrall") if not LINUX else ("bloodthrall-desktop", "/Resources/bloodthrall", "/bin/Bloodthrall")
    place, ready = apps + "/" + name, apps + "/." + name + ".update"
    public, config = make_key(c.dir + "/key.pem"), home + "/.config/bloodthrall/updates"
    env = {"HOME": home, "PATH": "/usr/bin:/bin", "LANG": "en_US.UTF-8"}
    os.makedirs(home)

    def make(to, version):
        copy_program(to + inside, public, version)
        for path, text in ((window, "#!/bin/sh\nsleep 30\n"), ("/bin/bloodthrall-desktop", "#!/bin/sh\necho \"$0\" >> %s\n" % opened)):
            os.makedirs(os.path.dirname(to + path), exist_ok=True)
            with open(to + path, "w") as f:
                f.write(text)
            os.chmod(to + path, 0o755)
        # It would open a real window.
        with open(to + inside + "/bin/bloodthrall") as f:
            text = f.read()
        assert text.count("/usr/bin/open -n ") == 1
        with open(to + inside + "/bin/bloodthrall", "w") as f:
            f.write(text.replace("/usr/bin/open -n ", "%s/open " % c.dir))

    with open(c.dir + "/open", "w") as f:
        f.write('#!/bin/sh\necho "$1/bin/bloodthrall-desktop" >> %s\n' % opened)
    os.chmod(c.dir + "/open", 0o755)
    make(place, "1.0.0")

    def prepare(version):
        shutil.rmtree(ready, ignore_errors=True)
        make(ready + "/new", version)
        with open(ready + "/version", "w") as f:
            f.write(version + "\n")

    def version():
        return subprocess.run([place + inside + "/bloodthrall", "--version"], capture_output=True, text=True).stdout.strip()

    def go():
        """The shell is in the place of the window, and ends just after."""
        return subprocess.run(["/bin/sh", "-c", '"$0" update restart; exit $?', place + inside + "/bin/bloodthrall"], env=env, capture_output=True, text=True, timeout=20)

    def opens():
        for _ in range(100):
            if os.path.exists(opened):
                time.sleep(0.2)
                with open(opened) as f:
                    said = f.read()
                os.remove(opened)
                return said.split()
            time.sleep(0.1)
        raise AssertionError("it did not open again")

    def status():
        return subprocess.run([place + inside + "/bin/bloodthrall", "status"], env=env, capture_output=True, text=True).stdout

    r = go()
    assert r.returncode == 1 and "no update ready" in r.stderr, r
    for old in ("1.0.0", "0.9.9", "x", ""):
        prepare(old)
        r = go()
        assert r.returncode == 1 and "no update ready" in r.stderr and version() == "1.0.0", r
    prepare("2.0.0")
    assert "update ready 2.0.0\n" in status()
    other = subprocess.Popen([place + window, "30"], executable="/bin/sleep")
    try:
        r = go()
        assert r.returncode == 1 and "another window" in r.stderr and version() == "1.0.0", r
    finally:
        other.kill()
        other.wait()
    # It cannot be put there: nothing changes, and the old one opens and says it.
    if os.getuid():
        os.chmod(apps, 0o555)
        try:
            assert go().returncode == 0
            assert opens() == [place + "/bin/bloodthrall-desktop"] and version() == "1.0.0"
        finally:
            os.chmod(apps, 0o755)
        assert "update failed " in status() and "was not modified" in status(), status()
    prepare("2.0.0")
    assert go().returncode == 0
    assert opens() == [place + "/bin/bloodthrall-desktop"] and version() == "2.0.0"
    assert os.listdir(apps) == [name] and not os.path.exists(config + "/failed") and "update ready" not in status(), os.listdir(apps)
