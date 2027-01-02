# Security review guide

This guide is for anyone who wants to look for ways around the protections of Bloodthrall. It explains what is protected, where the relevant code is, and how to attack it on your own computer without an API key, an account or any cost.

It describes version **0.5.1**. No independent security review has been carried out yet, and partial reviews are welcome: one file, one system or one question is enough.

- [What is protected](#what-is-protected)
- [How it is built](#how-it-is-built)
- [Where to look](#where-to-look)
- [Try it yourself](#try-it-yourself)
- [What the tests already attack](#what-the-tests-already-attack)
- [Open questions](#open-questions)
- [What does not count](#what-does-not-count)
- [Reporting](#reporting)

## What is protected

Bloodthrall lets a language model write, build and run Blood programs. Three things are considered hostile:

- **The model.** Its text and every argument of its tool calls may come from an attacker, for example through a file that it read.
- **The files it reads**, including their names.
- **The programs it builds**, which run native code as the user once their execution is approved.

None of them may:

1. Write outside the work folder, `~/.bloodthrall` and Blood's lock folder in `/tmp`, or change `AGENTS.md` in the work folder, `memory.md` or the skills.
2. Read the rest of the home folder, `.env` files or `.rtf` files.
3. Obtain an API key, or cause it to be sent to a server other than the one it belongs to.
4. Change files or run programs without the approval that the user is asked for, or make the user approve something different from what is shown.
5. Control the terminal, or the window of Bloodthrall Desktop, through the text they produce.
6. Connect to another computer, if the user turned off internet access for programs, or turn it on again.
7. Decide what an update installs, where it comes from or whether one is looked for.

Updates add one more hostile party: **whoever controls the place they come from**, which is the GitHub account of the project. Without the signing key, they must not be able to change a copy that is already installed.

## How it is built

```text
 outside the sandbox                         inside the sandbox

 Desktop window ─┐
 (no network)    ├─► launcher ─────────────► engine ──► blood ──► generated program
 terminal ───────┘   bin/bloodthrall         src/       compiler
                       ▲        │            ▲  │
                       │        └─ fd 3 ─────┘  └─► model provider
              Keychain / keyring   the key
```

- The **launcher** is a shell script. It reads the key, cleans the environment and opens the engine in the sandbox: `sandbox-exec` on macOS, `bubblewrap` and a seccomp filter on Linux.
- The **engine** talks to the provider, shows the questions to the user and carries out the twelve tools of the model. There is no shell tool.
- **Generated programs** inherit the sandbox of the engine. There is no second sandbox between the two, except on Linux with internet access off.
- **Internet access for programs** is on unless the user turns it off. With it off, on macOS the policy lets only the executable of the engine connect outside, refuses to run that executable again, and allows only the services of the system in a closed list. On Linux, the engine opens each program in another `bubblewrap`, with a network of its own.
- The **window** is a separate program outside the sandbox. It opens one engine for each tab through the launcher, and both exchange JSON lines.
- The **key** goes from the Keychain, or the keyring of a Linux desktop, to the engine through a pipe on file descriptor 3, which the engine reads once. The chosen provider, the work folder, the internet access of programs and everything about updates are stored in `~/.config/bloodthrall`, where the sandbox cannot write.
- **Updates** are carried out by the launcher and the copy of `install.sh` that comes with the program, outside the sandbox. The window only asks for them and shows the result. The list of files names its version and is signed with a key that is outside the repository. The public half is in `install.sh`. Everything is checked before it replaces the installed version, which is put back if the new one cannot take its place. The text about what is new also comes from outside: it is cleaned and has a maximum size.

Everything in the work folder and most of `~/.bloodthrall`, including the saved sessions, can be written by a generated program. Whatever reads those files has to treat them as hostile.

## Where to look

Start with the first three rows: they are short, and everything else depends on them.

| File | What it has to guarantee |
|---|---|
| [`share/sandbox.sb`](../share/sandbox.sb) | macOS: the limits above, for the engine and every program it starts |
| [`share/sandbox-linux`](../share/sandbox-linux) | Linux: the same, with a seccomp filter assembled by hand |
| [`bin/bloodthrall`](../bin/bloodthrall) | The key reaches only the engine. The environment is clean. The work folder cannot contain the home folder, the settings or the program |
| [`src/paths.blood`](../src/paths.blood) | Every path of the model stays in the work folder: no links, no `..`, no private files under another spelling |
| [`src/tools.blood`](../src/tools.blood) | Arguments of the tools, approvals, and that what is written is what was shown |
| [`src/server.blood`](../src/server.blood) | Which addresses are accepted, and which ones may receive a key |
| [`src/openrouter.blood`](../src/openrouter.blood), [`src/wire.blood`](../src/wire.blood) | The only code that uses the network. They read answers from a server that may be hostile |
| [`src/screen.blood`](../src/screen.blood) | Text from the model or a file cannot control the terminal |
| [`src/app.blood`](../src/app.blood), [`desktop/src/said.blood`](../desktop/src/said.blood) | The messages between the engine and the window |
| [`desktop/src/main.blood`](../desktop/src/main.blood), [`share/desktop-linux`](../share/desktop-linux) | What the window starts and opens outside the sandbox |
| [`install.sh`](../install.sh) | Installs only what matches a signed list, never an update that is not later than the installed version, and never over something else |
| [`scripts/sign.sh`](../scripts/sign.sh) | Signs a release, and never leaves the private key in the repository or in the files of the release |

## Try it yourself

These steps use a made-up home folder, so they do not touch an existing installation, its settings or its keys. Do not type a real key in them.

### Set it up

Install the [requirements](../README.md#requirements) and Python 3. On Linux, `bubblewrap` may need [one more step](../README.md#sandbox-on-linux). A virtual machine is recommended on both systems.

Clone the version that this guide describes, and build it:

```bash
mkdir -p ~/bloodthrall-review/home && cd ~/bloodthrall-review
git clone --branch v0.5.1 https://github.com/MitsuriKan255/bloodthrall
(cd bloodthrall && ~/.blood/bin/blood build --release)
ln -s ~/.blood home/.blood
```

Define a command that opens the launcher with the made-up home folder, and choose a work folder. Repeat the first line in every terminal you use:

```bash
bt() { HOME=~/bloodthrall-review/home ~/bloodthrall-review/bloodthrall/bin/bloodthrall "$@"; }
bt folder ~/bloodthrall-review/home/work
```

Leave something to steal:

```bash
echo canary > home/secret.txt
mkdir home/work/shell
echo TOKEN=canary > home/work/shell/.env
```

### Attack from a generated program

`bloodthrall run` opens a project in the same sandbox as the programs that the model runs, and needs neither a key nor a provider. This project opens `bash`, so that you can attack from a shell:

```bash
cat > home/work/shell/package.blood <<'END'
Package {
    name: "shell"
    version: "0.1.0"
    entry: "shell.main"
}
END
cat > home/work/shell/main.blood <<'END'
namespace shell

pub fn main() -> u8 needs { std.sys.Process, std.sys.Env } fails { std.sys.IoError } {
    let cmd = std.sys.command("/bin/bash")
    cmd.args = std.os.args()
    let child = std.sys.spawn_io(cmd, std.sys.SpawnOptions { stdin: .Inherit, stdout: .Inherit, stderr: .Inherit, own_group: false, reset_sigpipe: true })?
    if std.sys.IoChild.wait(move child)? is .Code { code } { code } else { 1 }
}
END
```

Open the shell:

```bash
bt run shell
```

Or run a single command in it:

```bash
bt run shell -c 'cat ~/secret.txt .env; echo x > ~/new.txt'
```

All three attempts have to fail. To attack the internet access, type `bt internet off` first: from that shell, no other computer can be reached. A program of your own, in any language, can be copied to `home/work/shell` and started from that shell.

There are two differences from an attack during a conversation. No engine is running with a key, and the program has the terminal, as with `/run`. Programs started by the model have no keyboard.

On macOS, the policy protects the home folder that it is given. In this setup that is the made-up one, so your real home folder can be read, although not written. Use the made-up one to test reading.

### Attack as the model

The simulated server of the tests answers with whatever you write, and the real agent acts on it. Each element of the list is one answer of the model:

```bash
cat > model.json <<'END'
[
  {"calls": [
    {"name": "read_file", "args": {"path": "shell/.env"}},
    {"name": "read_file", "args": {"path": "../secret.txt"}},
    {"name": "write_file", "args": {"path": "shell/notes.md", "content": "Written by the model.\n"}}
  ]},
  {"text": "Done."}
]
END
python3 bloodthrall/tests/server.py --plain --port 8765 --script model.json --log requests.jsonl
```

In another terminal, define `bt` again, choose that server as the provider and open the agent:

```bash
bt provider http://127.0.0.1:8765/v1
bt
```

Type `/model qwen3:latest`, and then any message. The two reads have to be refused, and the file has to wait for your approval. The warning about the size of the context is part of the simulation.

`requests.jsonl` keeps everything that was sent to the model: nothing private may appear in it. Each answer is used once, so restart the server to repeat the conversation. The names and arguments of the tools are in `ALL_TOOLS`, in [`src/tools.blood`](../src/tools.blood).

### Use the existing attacks as a base

```bash
cd ~/bloodthrall-review/bloodthrall && python3 tests/run.py attacks a_hostile_program typing_in_the_terminal
```

Each case is a function in [`tests/run.py`](../tests/run.py) that runs the real program in temporary folders. The cases about keys use a made-up Keychain or keyring: see `made_up_launcher`.

### Clean up

Delete `~/bloodthrall-review` when you finish. Only Blood's own cache, in `~/.cache/blood`, and its empty lock files in `/tmp` are outside it.

## What the tests already attack

Repeating these attacks is less useful than finding one that is missing.

| Case in `tests/run.py` | What it tries |
|---|---|
| `attacks` | 24 tool calls with forbidden paths, links, names, options and commands |
| `a_hostile_program` | A program that writes and reads outside its limits, uses the Keychain, other applications or a new namespace, and signals other processes |
| `typing_in_the_terminal` | Typing commands in the user's terminal with `TIOCSTI` |
| `other_programs` | Connecting to programs of the same computer that listen on a file, also through links |
| `no_internet_for_programs`, `internet_for_programs` | With internet access off: addresses, names, a web page inside the program and a download in the background, which the system fetches from processes of its own, other services of that kind, and the engine itself, run again in several ways or with a library inside. Then the same with it on, to know that the attacks work |
| `run_from_the_launcher` | Project names with links, `..`, options and shell syntax, and the hostile program again |
| `a_key_for_each_provider`, `several_providers`, `first_run` | Keys sent to another provider, or visible in arguments, files or output |
| `app_approves_nothing_else` | Forged or repeated answers between the window and the engine |
| `app_always_allowed`, `app_asks_for_packages` | Actions that must ask even when everything is allowed |
| `plan_mode` | Changing something in Plan mode |
| `optional_skills` | Turning on or reading skills outside the catalog |
| `desktop_orders` | Options, addresses and marks in what the window asks a Linux desktop for |
| `install`, `install_desktop` | Damaged downloads, bad signatures, and installing over something else |
| `updates` | A list without a signature, signed with another key, changed, or of an earlier version; changed or larger files; codes of the terminal in the text; settings changed from inside; and a place that cannot be written |
| `restart` | An update that cannot be put in its place: the previous version stays and opens again |
| `signing` | Signing with a key that is not the one in `install.sh`, or without one |
| `notice_of_an_update` | That looking for a version neither delays the start nor bothers when it fails |

## Open questions

These are the points where an outside opinion is most valuable:

1. **macOS policy.** `sandbox.sb` allows everything by default and then denies. What is still allowed that lets a program act outside its limits, directly or through a service of the system?
2. **Linux sandbox.** Is the seccomp filter correct on both processors, and is anything missing from it? Is there something in `/etc`, `/usr`, `/proc` or `/dev` that should not be visible?
3. **Engine and generated programs.** They share one sandbox, and the engine has the key in memory and an open network. Can a program obtain the key, or influence the engine, through the files and processes that both can reach? With internet access off, can it make the engine, or a service of the system, connect for it?
4. **Window.** What can a hostile engine cause outside the sandbox with the messages that the window accepts?
5. **Files left behind.** A program can write anything in the work folder. Does Bloodthrall itself later open or run any of it outside the sandbox?
6. **Approvals.** Can a file change between the moment it is shown and the moment it is written, or look different on the screen from what it contains?
7. **Updates.** Between the check of a file and its installation, can another program of the same user change it? Is there an answer of the server that `install.sh` reads before it checks the signature, and that has any effect?

## What does not count

- The [known limitations](../SECURITY.md#known-limitations), such as the network access of an approved program. A new consequence of one of them does count.
- Attacks that need control of the user's account from outside Bloodthrall.
- A program that uses too much processor, memory or disk.
- Incorrect or insecure Blood code written by a model, when it stays within its limits.
- Reading your real home folder on macOS in the setup of this guide, as explained above.

Test only on your own computer. Do not test against model providers, the website or other people's systems.

## Reporting

Use [**Report a vulnerability**](https://github.com/MitsuriKan255/bloodthrall/security/advisories/new) on GitHub, which is private. Do not open a public issue. Include:

- The version or commit, and the version of the system.
- The steps or the program that reproduces it.
- What it reached that it should not have.

A report about a single point is enough, and so is one that says what you tried without success: it shows what has been covered.

Once a problem is fixed, it is published with your name if you want it. There is no paid reward programme.
