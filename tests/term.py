"""A terminal for tests: runs Bloodthrall inside its sandbox, types, and reads the screen."""
import fcntl, json, os, pty, re, select, signal, struct, subprocess, termios, time, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
PROGRAM = os.path.dirname(HERE)
LINUX = os.uname().sysname == "Linux"
HOME = os.path.expanduser("~")
TOKEN = re.compile(r"\x1b\[([0-9;:?<>=]*)([ -/]*)([@-~])|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[P_].*?\x1b\\|\x1b[^\[\]P_]|([\x00-\x1a\x1c-\x1f])|([^\x1b\x00-\x1f])", re.S)


class Term:
    def __init__(self, work, settings, api=None, args=(), cols=100, rows=36, key=None, sandbox=True, cmd=None, env=None, plain=False, internet=True):
        self.c, self.r, self.raw, self.rest, self.code = cols, rows, "", "", None
        self.reset()
        if cmd is None:
            cmd, env = self.command(work, settings, api, args, sandbox, plain, internet)
        pipe = os.pipe() if key else None
        if pipe:
            os.write(pipe[1], key.encode())
            os.close(pipe[1])
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            if pipe:
                os.dup2(pipe[0], 3)
                os.set_inheritable(3, True)  # it may have been 3 already
            time.sleep(0.2)
            os.execve(cmd[0], cmd, env)
        if pipe:
            os.close(pipe[0])
        self.size(cols, rows, False)

    @staticmethod
    def command(work, settings, api, args, sandbox=True, plain=False, internet=True):
        env = {"HOME": HOME, "PATH": "/usr/bin:/bin", "GIT_CONFIG_GLOBAL": "/dev/null", "TERM": "xterm-256color",
               "COLORTERM": "truecolor", "LANG": "en_US.UTF-8", "TMPDIR": settings + "/tmp",
               "XDG_CACHE_HOME": settings + "/cache", "BLOODTHRALL_WORK": work, "BLOODTHRALL_HOME": settings,
               "BLOODTHRALL_SHARE": PROGRAM + "/share", "BLOODTHRALL_INTERNET": "on" if internet else "off"}
        if api:
            env["BLOODTHRALL_API"] = api
            if not plain:
                env["BLOODTHRALL_FAKE_OPENROUTER"] = "1"
            elif plain is not True:
                env["BLOODTHRALL_FAKE_PROVIDER"] = plain
        cmd = [PROGRAM + "/bloodthrall", *args]
        real = os.path.realpath(work)
        if sandbox and LINUX:
            env["TMPDIR"] = "/tmp"
            cmd = [PROGRAM + "/share/sandbox-linux", real, os.path.realpath(settings), PROGRAM, *cmd]
        elif sandbox:
            cmd = ["/usr/bin/sandbox-exec", "-D", "HOME=" + HOME, "-D", "WORK=" + real, "-D", "PARENT=" + os.path.dirname(real),
                   "-D", "SETTINGS=" + os.path.realpath(settings), "-D", "PROGRAM=" + PROGRAM, "-D", "LOCKS=/private/tmp/blood-locks-%d" % os.getuid(), "-D", "INTERNET=" + ("on" if internet else "off"), "-f", PROGRAM + "/share/sandbox.sb", *cmd]
        return cmd, env

    def reset(self):
        self.g = [[(" ", None, None, 0)] * self.c for _ in range(self.r)]
        self.x = self.y = self.bold = 0
        self.f = self.b = None
        self.top, self.bottom = 0, self.r

    def size(self, cols, rows, tell=True):
        self.c, self.r = cols, rows
        self.reset()
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
        if tell:
            os.kill(self.pid, signal.SIGWINCH)

    def pump(self, seconds=0.05):
        end = time.time() + seconds
        while True:
            left = end - time.time()
            if not select.select([self.fd], [], [], max(0, left))[0]:
                return True
            try:
                data = os.read(self.fd, 1 << 16)
            except OSError:
                return False
            if not data:
                return False
            self.feed(data)

    def feed(self, data):
        self.pending = getattr(self, "pending", b"") + data
        text = self.pending.decode("utf8", "ignore")
        cut = len(self.pending)
        for back in range(1, 4):  # a character split in two
            try:
                text = self.pending[:cut].decode("utf8")
                break
            except UnicodeDecodeError:
                cut -= 1
        self.pending = self.pending[cut:]
        self.raw += text
        s = self.rest + text
        pos = 0
        while pos < len(s):
            m = TOKEN.match(s, pos)
            if not m:
                break
            self.apply(m)
            pos = m.end()
        self.rest = s[pos:]

    def apply(self, m):
        p, k, ctl, ch = m[1], m[3], m[4], m[5]
        g, c, r = self.g, self.c, self.r
        if ch:
            wide = 2 if unicodedata.east_asian_width(ch) in "WF" else 1
            if 0 <= self.y < r and 0 <= self.x < c:
                g[self.y][self.x] = (ch, self.f, self.b, self.bold)
            self.x += wide
        elif ctl:
            if ctl == "\r": self.x = 0
            elif ctl == "\n":
                if self.y == self.bottom - 1: g[self.top:self.bottom] = g[self.top + 1:self.bottom] + [[(" ", None, self.b, 0)] * c]
                elif self.y < r - 1: self.y += 1
            elif ctl == "\b": self.x = max(0, self.x - 1)
        elif k and not p.startswith(("?", "<", ">", "=")):
            n = [int(q) if q.isdigit() else 0 for q in re.split("[;:]", p)] or [0]
            a = n[0]
            one = max(a, 1)
            blank = (" ", None, self.b, 0)
            if k in "Hf": self.y, self.x = one - 1, (max(n[1], 1) if len(n) > 1 else 1) - 1
            elif k == "G": self.x = one - 1
            elif k == "d": self.y = one - 1
            elif k == "C": self.x += one
            elif k == "D": self.x = max(0, self.x - one)
            elif k == "B": self.y += one
            elif k == "A": self.y = max(0, self.y - one)
            elif k == "r":
                self.top, self.bottom, self.x, self.y = one - 1, (n[1] if len(n) > 1 and n[1] else r), 0, 0
            elif k in "ST":
                z = g[self.top:self.bottom]
                v = [[blank] * c for _ in range(min(one, len(z)))]
                g[self.top:self.bottom] = z[one:] + v if k == "S" else v + z[:len(z) - one]
            elif k == "K" and self.y < r:
                lo, hi = (self.x, c) if a == 0 else (0, self.x + 1) if a == 1 else (0, c)
                for q in range(lo, min(hi, c)): g[self.y][q] = blank
            elif k == "X" and self.y < r:
                for q in range(self.x, min(c, self.x + one)): g[self.y][q] = blank
            elif k == "J":
                if a == 2: self.g = [[blank] * c for _ in range(r)]
                elif a == 0:
                    for yy in range(self.y, r):
                        for q in range(self.x if yy == self.y else 0, c): g[yy][q] = blank
            elif k == "m":
                j = 0
                while j < len(n):
                    v = n[j]
                    if v == 0: self.f = self.b = None; self.bold = 0
                    elif v == 1: self.bold = 1
                    elif v == 22: self.bold = 0
                    elif v == 39: self.f = None
                    elif v == 49: self.b = None
                    elif v in (38, 48) and j + 4 < len(n) and n[j + 1] == 2:
                        col = "#%02x%02x%02x" % tuple(n[j + 2:j + 5])
                        j += 4
                        if v == 38: self.f = col
                        else: self.b = col
                    j += 1

    def text(self):
        return "\n".join("".join(cell[0] for cell in row).rstrip() for row in self.g)

    def wait(self, text, seconds=15):
        """Waits until `text` is on screen."""
        end = time.time() + seconds
        while time.time() < end:
            alive = self.pump(0.03)
            if text in self.text():
                return
            if not alive:
                break
        raise AssertionError("not on screen: %r\n%s" % (text, self.text()))

    def idle(self, seconds=60):
        """Waits until Bloodthrall is doing nothing."""
        end, quiet = time.time() + seconds, 0
        while quiet < 5 and time.time() < end:
            self.pump(0.2)
            quiet = 0 if "to stop" in self.text() else quiet + 1

    def send(self, text, pause=0.08):
        os.write(self.fd, text.encode() if isinstance(text, str) else text)
        self.pump(pause)

    def line(self, text):
        self.send(text)
        self.send("\r")

    def finish(self, seconds=5):
        """Waits for the program to end and returns its exit code."""
        end = time.time() + seconds
        while time.time() < end:
            self.pump(0.05)
            p, st, self.usage = os.wait4(self.pid, os.WNOHANG)
            if p:
                self.code = os.waitstatus_to_exitcode(st)
                return self.code
        self.kill()
        raise AssertionError("did not exit")

    def kill(self):
        if self.code is None:
            try:
                os.kill(self.pid, signal.SIGKILL)
                os.waitpid(self.pid, 0)
            except (ProcessLookupError, ChildProcessError):
                pass
            self.code = -9


class Pipe:
    """The same program as `Term`, with `--app` and pipes instead of a terminal: reads JSON lines."""
    def __init__(self, work, settings, api=None, args=(), plain=False, cmd=None, env=None, internet=True):
        if cmd is None:
            cmd, env = Term.command(work, settings, api, ("--app", *args), plain=plain, internet=internet)
        self.p = subprocess.Popen(cmd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.pid, self.raw, self.rest, self.messages, self.at, self.ended = self.p.pid, b"", b"", [], 0, False

    def write(self, data):
        self.p.stdin.write(data)
        self.p.stdin.flush()

    def send(self, do, **fields):
        self.write((json.dumps({"do": do, **fields}) + "\n").encode())

    def pump(self, seconds=0.05):
        """Reads what arrives. Every line has to be one message."""
        end = time.time() + seconds
        while not self.ended:
            if not select.select([self.p.stdout], [], [], max(0, end - time.time()))[0]:
                return True
            data = os.read(self.p.stdout.fileno(), 1 << 16)
            self.ended = not data
            self.raw += data
            *lines, self.rest = (self.rest + data).split(b"\n")
            self.messages += [json.loads(line) for line in lines]
        return False

    def wait(self, what, seconds=30, **fields):
        """The next message of this kind, with these values. The ones before it are left behind."""
        end = time.time() + seconds
        while True:
            while self.at < len(self.messages):
                m = self.messages[self.at]
                self.at += 1
                if m["is"] == what and all(m.get(k) == v for k, v in fields.items()):
                    return m
            if time.time() > end or self.ended:
                raise AssertionError("no %r %r\n%s" % (what, fields, self.text()))
            self.pump(0.03)

    def text(self):
        return "\n".join(json.dumps(m, ensure_ascii=False)[:300] for m in self.messages[-20:])

    def finish(self, seconds=5):
        """Waits for the program to end and returns its exit code."""
        end = time.time() + seconds
        while self.p.poll() is None and time.time() < end:
            self.pump(0.05)
            time.sleep(0.01)
        if self.p.poll() is None:
            self.kill()
            raise AssertionError("did not exit\n" + self.text())
        self.pump(0.2)
        return self.p.returncode

    def close(self, seconds=2.5):
        """Closes its input, as a window that goes away, and returns the exit code."""
        self.p.stdin.close()
        return self.finish(seconds)

    def kill(self):
        if self.p.poll() is None:
            self.p.kill()
        self.p.wait()
