<p align="center">
  <img src="docs/images/banner.svg" alt="Bloodthrall" width="100%">
</p>

<h1 align="center">Bloodthrall</h1>

<p align="center"><strong>A terminal coding agent for the <a href="https://blood-lang.org">Blood</a> programming language, written in Blood.</strong></p>

<p align="center"><a href="https://bloodthrall.pages.dev"><strong>bloodthrall.pages.dev</strong></a></p>

<p align="center">
  <a href="#platforms">Platforms</a> ·
  <a href="#installation">Installation</a> ·
  <a href="#getting-started">Getting started</a> ·
  <a href="#usage">Usage</a> ·
  <a href="#configuration">Configuration</a> ·
  <a href="#security">Security</a> ·
  <a href="CONTRIBUTING.md">Contributing</a> ·
  <a href="LICENSE">License</a> ·
  <a href="https://ko-fi.com/mitsurikan255">Support</a>
</p>

Bloodthrall turns a request in plain language into a working Blood project. It writes the code and its tests, presents every change for approval, runs the compiler and the test suite, and corrects the errors they report. It works with models on [OpenRouter](https://openrouter.ai), with local models through [Ollama](https://ollama.com) or [LM Studio](https://lmstudio.ai), and with any other OpenAI-compatible API. The model must support tool calling.

Blood is a recent language, and most models have little knowledge of it. Bloodthrall includes the official Blood skill and gives the model access to the compiler's own documentation.

> [!WARNING]
> Bloodthrall is at an early stage of development, as is Blood itself. Version 0.3.0 targets **Blood 0.0.30** and supports **macOS on Apple Silicon**, and **Linux** as a beta. A desktop app and a version for Windows are [coming soon](#platforms).

## Features

<table>
<tr><td width="200"><b>Blood only</b></td><td>Creates and maintains projects written exclusively in Blood, including their tests.</td></tr>
<tr><td><b>Automatic verification</b></td><td>Runs <code>blood check</code> and <code>blood test</code> on changed projects. Failures are returned to the model for correction, up to five times per request.</td></tr>
<tr><td><b>Language reference</b></td><td>Includes the official Blood skill, with its reference and examples, and searches the compiler guide, the standard library and the package catalog.</td></tr>
<tr><td><b>Approval of changes</b></td><td>Shows a diff of each change and requests permission once or for the session. <code>/undo</code> reverts the changes of the last request.</td></tr>
<tr><td><b>Sandboxed execution</b></td><td>Runs in a sandbox, on macOS and on Linux, that restricts writing to the work folder, the application's own data and the lock files of Blood.</td></tr>
<tr><td><b>Protected credentials</b></td><td>Stores API keys in the macOS Keychain or in the keyring of the Linux desktop, never in files or environment variables. Each key is sent only to the provider it belongs to.</td></tr>
<tr><td><b>Model choice</b></td><td>Uses OpenRouter, a local model without a key or cost, or any OpenAI-compatible API. <code>/model</code> switches models. With OpenRouter, it displays the cost of the conversation and requests only providers that, according to OpenRouter, do not collect user data.</td></tr>
<tr><td><b>Version migration</b></td><td><code>/migrate</code> moves a project to the installed version of Blood. Blood's own conversion tool makes the mechanical changes, and the model only corrects what still fails.</td></tr>
<tr><td><b>Learning mode</b></td><td><code>/learn</code> explains each change, each compiler error and each language concept as it appears, for users who are learning Blood.</td></tr>
<tr><td><b>Saved sessions</b></td><td>Stores conversations locally, to be resumed with <code>/resume</code> or <code>bloodthrall --continue</code>.</td></tr>
</table>

<p align="center">
  <img src="docs/images/permission.svg" alt="A proposed change shown as a diff, with the options yes, yes for this session, and no" width="88%">
</p>

<details>
<summary><strong>Example: a compiler error detected, corrected and tested</strong></summary>
<br>
<p align="center">
  <img src="docs/images/session.svg" alt="The compiler reports an error, Bloodthrall corrects it, adds a test, and both check and test pass" width="88%">
</p>
</details>

## Platforms

| Platform | Status |
|---|---|
| Terminal, macOS (Apple Silicon) | Available |
| Terminal, Linux (x86_64 and ARM64) | Beta |
| Terminal, Windows | Coming soon |
| Desktop app | Coming soon |

## Installation

### Requirements

- One of these systems:
  - macOS 15 or later on Apple Silicon, with the Xcode Command Line Tools (`xcode-select --install`)
  - Linux with glibc 2.38 or later, such as Ubuntu 24.04, with Git, `bubblewrap` and Clang: version 16 or later on x86_64, and 18 or later on ARM64. On x86_64, Blood requires a processor with AVX2. Debian and Ubuntu: `sudo apt install clang git bubblewrap`
- [Blood](https://blood-lang.org) 0.0.30. The installer offers to install it.
- One model provider: an [OpenRouter](https://openrouter.ai) account with available credit, a local server such as [Ollama](https://ollama.com) or [LM Studio](https://lmstudio.ai), or another service with an OpenAI-compatible API

### Prebuilt release

Download and install the latest release. Nothing is compiled:

```bash
curl -fsSL https://raw.githubusercontent.com/MitsuriKan255/bloodthrall/main/install.sh | sh
```

The installer verifies the checksum of the download, places the program in `~/.local/share/bloodthrall` and links the command into `~/.local/bin`. The release is not notarised by Apple. Downloads made in a browser, unlike those of the command above, may be blocked by macOS.

### Sandbox on Linux

Bloodthrall does not run without its sandbox, which is made with `bubblewrap`. Ubuntu 24.04 and later do not let `bubblewrap` create one by default. If Bloodthrall reports it, turn on the profile that Ubuntu provides for this purpose. It applies to every program that uses `bubblewrap`:

```bash
sudo apt install apparmor-profiles
```

```bash
sudo ln -s /usr/share/apparmor/extra-profiles/bwrap-userns-restrict /etc/apparmor.d/
```

```bash
sudo apparmor_parser -r /etc/apparmor.d/bwrap-userns-restrict
```

Docker and other containers do not let it either, unless they are given more privileges.

### Build from source

1. Install Blood 0.0.30, if it is not already installed:

   ```bash
   curl -fsSL https://blood-lang.org/install.sh | sh -s -- --version 0.0.30
   ```

2. Clone the repository and run the installer:

   ```bash
   git clone https://github.com/MitsuriKan255/bloodthrall.git
   cd bloodthrall
   ./install.sh
   ```

3. Start Bloodthrall:

   ```bash
   bloodthrall
   ```

The installer builds the program in the cloned folder and links the command into `~/.local/bin`. The cloned folder must therefore be kept.

In both cases, if `~/.local/bin` is not in your `PATH`, the installer shows how to add it.

## Getting started

The first time it runs, `bloodthrall` requests the settings it needs:

```text
BLOODTHRALL · the coding agent for the Blood language

1. Work folder
   Location for your projects. Bloodthrall can only modify files in this folder.
   Folder [~/Bloodthrall]:

2. Model provider
   1  OpenRouter   hundreds of models, paid by use (recommended)
   2  Ollama       models on this computer, without a key or cost
   3  LM Studio    models on this computer, without a key or cost
   4  Other        any service with an OpenAI-compatible API
   Provider [1]:

3. OpenRouter key
   Create a key at https://openrouter.ai/settings/keys. Setting a spending limit is recommended.
   The key is stored in the macOS Keychain. Input is hidden.
   Paste the key and press Enter:
   Validating… valid.
```

On Linux, the key is stored in the keyring of the desktop, if the system has `secret-tool` (package `libsecret-tools` on Debian and Ubuntu). Without one, as on a server, the key is not stored: Bloodthrall requests it each time it starts.

Once the setup is complete, describe the program you need, for example: `Create a tip calculator with tests`.

> [!NOTE]
> Application firewalls such as LuLu or Little Snitch must allow `bloodthrall` to connect to the chosen provider. They may request authorization again after an update. While the connection is blocked, Bloodthrall reports "Connection failed".

## Usage

### Command line

| Command | Description |
|---|---|
| `bloodthrall` | Start a conversation |
| `bloodthrall "prompt"` | Start with a request |
| `bloodthrall --continue` | Resume the last conversation |
| `bloodthrall provider [name]` | Show or change the model provider: `openrouter`, `ollama`, `lmstudio` or an address |
| `bloodthrall key` | Store or replace the key of the current provider |
| `bloodthrall folder [path]` | Show or change the work folder |
| `bloodthrall --version` | Show the version |

### Slash commands

| Command | Description |
|---|---|
| `/help` | List the available commands |
| `/new`, `/clear` | Start a new conversation |
| `/model [name]` | Show, search or change the model |
| `/project [name]` | Show or change the current project |
| `/resume` | Resume an earlier session |
| `/compact` | Summarise the conversation to reduce its length |
| `/init` | Generate the project's `AGENTS.md` |
| `/skills` | List the installed skills |
| `/permissions` | Show or reset the permissions granted |
| `/learn [topic]` | Turn learning mode on or off, or request a lesson on a topic |
| `/migrate [version]` | Move the current project to the installed version of Blood |
| `/undo` | Revert the file changes of the last request |
| `/cost` | Show the cost of the session |
| `/exit`, `/quit` | Close Bloodthrall |

### Keyboard

| Key | Action |
|---|---|
| `Enter` | Send the request |
| `Shift+Enter` or `Ctrl+J` | Add a line |
| `Up` and `Down` | Bring back previous requests, or move between lines |
| `Tab` | Complete the selected command |
| `Page Up` and `Page Down` | Scroll the conversation |
| `Esc` | Stop the current operation |
| `Ctrl+C` | Stop the current operation, clear the text, or exit when there is neither |

## Configuration

### Model providers

Run `bloodthrall provider` to choose one. Each provider keeps its own key and its own model.

| Provider | Command | Key | Cost |
|---|---|---|---|
| OpenRouter | `bloodthrall provider openrouter` | Required | Rates of the selected model |
| Ollama | `bloodthrall provider ollama` | Not needed | None |
| LM Studio | `bloodthrall provider lmstudio` | Not needed | None |
| Other | `bloodthrall provider https://api.example.com/v1` | If the service requires it | Rates of the service; not displayed |

Addresses must use HTTPS. Plain HTTP is accepted only for the same computer and for private IPv4 addresses. Keys are never sent over plain HTTP to another computer.

Services differ in how closely they follow the OpenAI format. The providers, including OpenRouter, have been tested with simulated servers only, not with real conversations; please report any incompatibility.

### Model

With OpenRouter, the default model is **DeepSeek V4.1 Flash 1214** (`deepseek/deepseek-v4.1-flash-1214`). Run `/model` followed by part of a name to search for alternatives.

With any other provider, `/model` lists the available models. If the provider has only one, it is selected automatically. If it does not report the context size of the model, specify it in tokens: `/model name 65536`.

### Local models

- The model must support tool calling. Small models often produce incorrect Blood code: the quality of the result depends on the model.
- Ollama and LM Studio may load models with a context too small for a coding agent, and discard the excess without notice. A context of at least 32768 tokens is recommended. In LM Studio, set it when loading the model. In Ollama, set it in the application settings or start the server as follows:

  ```bash
  OLLAMA_CONTEXT_LENGTH=32768 ollama serve
  ```

  Bloodthrall displays a warning when the server reports a smaller context than it needs.

### Learning mode

`/learn` turns on explanations of each change, each compiler error and each language concept the first time it appears. `/learn ownership` requests a lesson on a topic. The setting is remembered; `/learn off` disables it. Explanations increase the length of the replies and, with a paid provider, their cost.

### Migrating projects

Blood changes between versions. `/migrate` performs the following steps on the current project:

1. Converts a copy of the project with `blood rewrite`, the conversion tool included in Blood.
2. Displays every change and requests permission before writing them.
3. Runs `blood check` and `blood test`. If something still fails, the model corrects it with the help of Blood's own upgrade notes.

`/undo` reverts the migration. If the project does not declare its version in `package.blood`, specify it: `/migrate 0.0.27`. Update Blood first with `blood update`.

### Instructions

The following files are included in the instructions given to the model:

| File | Scope |
|---|---|
| `~/.bloodthrall/memory.md` | Personal preferences |
| `AGENTS.md` in the work folder | All projects |
| `AGENTS.md` in a project | That project |

### Skills

| Skill | Purpose |
|---|---|
| `blood` | Official Blood language skill. It is replaced automatically when the installed version of Blood changes |
| `review` | Reports defects in a project without modifying it |
| `privacy` | Detects credentials and personal data before a project is shared |

Skills are copied to `~/.bloodthrall/skills` on first run, where they can be edited. To add a skill, create `~/.bloodthrall/skills/<name>/SKILL.md` with a `name` and a `description` in its front matter. When the `blood` skill is replaced, the previous copy is kept in `~/.bloodthrall/skills/.replaced`.

## Security

The model has no shell access. It is limited to twelve tools that cover files, the Blood compiler, documentation and skills. Every file path is validated, and the application runs in a sandbox: on macOS, `sandbox-exec` with the policy defined in [`share/sandbox.sb`](share/sandbox.sb); on Linux, `bubblewrap` with the one defined in [`share/sandbox-linux`](share/sandbox-linux). Programs built and run by Bloodthrall inherit it:

- **Writing** is limited to the work folder, `~/.bloodthrall` and the folder in `/tmp` where Blood keeps its lock files. Instruction files and skills in those locations are read-only.
- **Reading** within the home folder is limited to those locations, the Blood installation and Bloodthrall itself. `.env` files cannot be read.
- **Access** to the Keychain or the keyring, the clipboard, SSH and other applications is denied. Linux has an exception, described below.

### Limitations

- Network access is not blocked. A generated program can connect to the internet once its execution is approved, so its code should be reviewed first.
- Requests, and the files read by the model, are sent to the chosen provider and, with OpenRouter, to the provider of the selected model. With a local server, they do not leave the computer. The setting against data collection applies to OpenRouter only.
- On Linux, `.env` files are protected if they existed when Bloodthrall started. Ones created later, by you or by a generated program, can be read until the next start. `AGENTS.md` and `memory.md` lose their protection until then if an editor replaces the file instead of writing to it.
- On Linux, a generated program can reach services of the same computer that listen on the network or on an abstract socket, which includes the X11 display of most desktops.
- The project has not undergone an independent security review.

See [SECURITY.md](SECURITY.md) for the security policy and instructions for reporting vulnerabilities.

## Updating

Prebuilt release: run the installation command again.

Built from source: run the following command in the cloned folder:

```bash
git pull && ./install.sh
```

## Uninstalling

Remove the command and the stored keys. On macOS, the second command removes one key each time it is run:

```bash
rm ~/.local/bin/bloodthrall
```

```bash
security delete-generic-password -s bloodthrall
```

On Linux, this one removes all of them:

```bash
secret-tool clear service bloodthrall
```

Then delete the program (`~/.local/share/bloodthrall` or the cloned folder), `~/.bloodthrall` (sessions, skills and settings) and `~/.config/bloodthrall`. The projects in the work folder are not affected.

## Development

| Path | Contents |
|---|---|
| `bin/` | Launcher: initial setup, provider, credentials and sandbox |
| `src/` | Application source and unit tests |
| `share/` | Sandbox policy, skills and default instruction files |
| `tests/` | End-to-end tests against simulated model servers |
| `scripts/` | Preparation of release files |
| `site/` | Website |
| `docs/` | Images used in this document and the script that generates them |

Run the unit tests and static checks:

```bash
blood check && blood test && blood lint
```

Run the end-to-end tests:

```bash
blood build --release && python3 tests/run.py
```

The tests require no API key and incur no cost. See [CONTRIBUTING.md](CONTRIBUTING.md) for the contribution process.

## Support the project

Bloodthrall is free and open source. If you find it useful, you can support its development on [Ko-fi](https://ko-fi.com/mitsurikan255).

## License

Bloodthrall is created by [MitsuriKan255](https://github.com/MitsuriKan255) and released under the [MIT License](LICENSE). Any copy or substantial part of the code must keep its copyright notice.

The license does not cover the name or the logo. Modified versions must use their own: see [Name and logo](TRADEMARKS.md).

The `blood` skill is part of the Blood project, Copyright (c) 2026 Anomaly, and is distributed under its own [MIT License](share/skills/blood/LICENSE). Bloodthrall is an independent project and is not affiliated with or endorsed by Anomaly, OpenRouter, Ollama or LM Studio. Prebuilt releases include the licenses of the components they contain in their `licenses` folder.
