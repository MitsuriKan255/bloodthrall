<p align="center">
  <img src="docs/images/banner.svg" alt="Bloody Code" width="100%">
</p>

<h1 align="center">Bloody Code 🩸</h1>

<p align="center"><strong>The terminal coding agent that only programs in <a href="https://blood-lang.org">Blood</a>, and is written in it.</strong></p>

<p align="center">
  <a href="#quick-install">Install</a> ·
  <a href="#first-run">First run</a> ·
  <a href="#commands">Commands</a> ·
  <a href="#safety">Safety</a> ·
  <a href="CONTRIBUTING.md">Contributing</a> ·
  <a href="LICENSE">MIT License</a>
</p>

Ask for a program and Bloody Code writes it in Blood, shows you every change before it touches a file, then compiles it, tests it and fixes what fails. You choose the model: it works with any on [OpenRouter](https://openrouter.ai) that can use tools. Blood is so new that models barely know it, so Bloody Code ships with the language's official skill and looks things up in the compiler's own guide as it writes.

> [!WARNING]
> Early software, for an early language. Version 0.1.0 is built for **Blood 0.0.30** and runs on **Macs with Apple Silicon** only.

<details open>
<summary><strong>What can Bloody Code do?</strong></summary>
<br>

<table>
<tr><td width="200"><b>Only Blood</b></td><td>It creates projects, writes the code and its tests, and never falls back to another language. If Blood cannot do something, it says so.</td></tr>
<tr><td><b>Checks its own work</b></td><td>After every change it runs <code>blood check</code> and <code>blood test</code>. If they fail, the errors go back to the model, up to five times, before it tells you it is done.</td></tr>
<tr><td><b>Knows the language</b></td><td>Blood's official skill is included, with its reference and examples. The model can also read <code>blood guide</code>, search signatures and find packages.</td></tr>
<tr><td><b>Asks first</b></td><td>You see the diff of each change and say yes, yes for this session, or no. <code>/undo</code> takes the last changes back.</td></tr>
<tr><td><b>Stays in one folder</b></td><td>It runs inside a macOS sandbox that only lets it write in the work folder you choose.</td></tr>
<tr><td><b>Keeps your key safe</b></td><td>The key lives in the macOS Keychain. It is never in a file, in the environment or on screen.</td></tr>
<tr><td><b>Any model</b></td><td>Change it with <code>/model</code>. The cost of the conversation is always on screen, and requests only go to providers that, according to OpenRouter, do not collect your data.</td></tr>
<tr><td><b>Picks up where you left</b></td><td>Sessions are saved on your Mac: <code>/resume</code> or <code>bloody-code --continue</code>.</td></tr>
</table>

</details>

<p align="center">
  <img src="docs/images/permission.svg" alt="Bloody Code shows a new file as a diff and asks: yes, yes for this session, or no" width="88%">
</p>

<details>
<summary><strong>A moment later: it finds its own mistake, fixes it and adds a test</strong></summary>
<br>
<p align="center">
  <img src="docs/images/session.svg" alt="The compiler finds an error, Bloody Code fixes it, adds a test, and both check and test pass" width="88%">
</p>
</details>

---

## Quick Install

You need:

- A Mac with Apple Silicon and macOS 15 or later
- Xcode Command Line Tools: `xcode-select --install`
- [Blood](https://blood-lang.org) 0.0.30
- An [OpenRouter](https://openrouter.ai) account with some credit

**1. Install Blood**, if you do not have it:

```bash
curl -fsSL https://blood-lang.org/install.sh | sh -s -- --version 0.0.30
```

**2. Get Bloody Code and build it:**

```bash
git clone https://github.com/MitsuriKan255/bloody-code.git
cd bloody-code
./install.sh
```

**3. Open it:**

```bash
bloody-code
```

`install.sh` builds the program where you cloned it and links the command into `~/.local/bin`, so keep the folder. If that is not in your `PATH`, it tells you how to add it.

## First run

The first time, `bloody-code` asks for two things and then opens:

```text
BLOODY CODE · a coding agent that only programs in Blood

1. Work folder
   Your projects go here. It is the only place where Bloody Code can change your files.
   Folder [~/Bloody-Code]:

2. OpenRouter key
   Create one at https://openrouter.ai/settings/keys (give it a spending limit).
   It is kept in the macOS Keychain, and it is not shown while you paste it.
   Paste it and press Enter:
   Checking it… it works.
```

Then type what you want, for example `a tip calculator with tests`. To change your answers later:

```bash
bloody-code key
```

```bash
bloody-code folder ~/Projects/blood
```

> [!NOTE]
> If you use a firewall such as LuLu or Little Snitch, allow `bloody_code` to connect to `openrouter.ai`. It may ask again after each update, because the program has changed. Until you allow it, you will see "Connection failed".

## Commands

| In the terminal | |
|---|---|
| `bloody-code` | Open it |
| `bloody-code "a snake game"` | Open it and start with that request |
| `bloody-code --continue` | Go on with the last conversation |
| `bloody-code key` | Save or change your OpenRouter key |
| `bloody-code folder [path]` | See or change the work folder |

| Inside | |
|---|---|
| `/help` | List the commands |
| `/new`, `/clear` | Start again |
| `/model [name]` | See, search or change the model |
| `/project [name]` | See or change the project |
| `/resume` | Go on with an earlier session |
| `/compact` | Summarise the conversation to free space |
| `/init` | Write the project's `AGENTS.md` |
| `/skills` | See the skills |
| `/permissions` | See or reset what you allowed |
| `/undo` | Undo the last file changes |
| `/cost` | What this session has cost |
| `/exit`, `/quit` | Close it |

`Enter` sends, `Esc` stops what it is doing and `Ctrl+C` exits.

## Skills and instructions

Three skills are included. They are copied to `~/.bloody-code/skills` the first time, and from then on they are yours to edit:

| Skill | For |
|---|---|
| `blood` | Writing Blood: the official skill of the language, for version 0.0.30 |
| `review` | Finding real bugs in a project, without editing anything |
| `privacy` | Looking for keys and personal data before you share a project |

To add one, create `~/.bloody-code/skills/<name>/SKILL.md` with a `name` and a `description` at the top.

Your own rules go in any of these files, and the model always reads them:

- `~/.bloody-code/memory.md`: how you like to work
- `AGENTS.md` in the work folder: rules for all your projects
- `AGENTS.md` in a project: rules for that one

## Models and cost

The default model is `deepseek/deepseek-v4.1-flash`, chosen for its low price. OpenRouter charges you for what you use; Bloody Code adds nothing. `/model` followed by part of a name searches the ones available.

## Safety

The model never gets a shell. It has twelve tools, for files, the Blood compiler, its documentation and the skills. Every file path is checked, and the whole program runs under `sandbox-exec` with the rules in [`share/sandbox.sb`](share/sandbox.sb), which the programs it builds and runs inherit:

- They can write only in the work folder and in `~/.bloody-code`, and cannot change your rules or skills.
- In your home folder they can read only those two, Blood and Bloody Code itself. `.env` files are never readable.
- They cannot reach the Keychain, the clipboard, SSH or other apps.

What it does **not** do:

- **It does not block the network.** A program written by the model could connect to the internet when you allow it to run. Read the code before you say yes.
- What you type and the files the model reads go to OpenRouter and the provider of the model.
- Nobody independent has reviewed its security yet. See [SECURITY.md](SECURITY.md).

## Update or uninstall

To update, in the folder you cloned:

```bash
git pull && ./install.sh
```

To uninstall, remove the command and the key. Your projects stay where they are:

```bash
rm ~/.local/bin/bloody-code
```

```bash
security delete-generic-password -s bloody-code -a openrouter
```

Then delete the cloned folder, `~/.bloody-code` (sessions, skills and settings) and `~/.config/bloody-code`.

## Development

```text
bin/        the bloody-code command: first run, key and sandbox
src/        the program, in Blood, with its unit tests
share/      the sandbox rules, the skills and the files copied on first run
tests/      the real program against a fake OpenRouter
docs/       the pictures of this page, and the script that draws them
```

```bash
blood check && blood test && blood lint
```

```bash
blood build --release && python3 tests/run.py
```

The tests use no key and cost nothing. [CONTRIBUTING.md](CONTRIBUTING.md) has the details.

## License

[MIT](LICENSE). The `blood` skill is part of the Blood project, Copyright (c) 2026 Anomaly, also under [MIT](share/skills/blood/LICENSE).

Bloody Code is an independent project. It is not made or endorsed by Anomaly or OpenRouter.
