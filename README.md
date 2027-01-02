<p align="center">
  <img src="docs/images/banner.svg" alt="Bloodthrall" width="100%">
</p>

<h1 align="center">Bloodthrall</h1>

<p align="center"><strong>A coding agent for the <a href="https://blood-lang.org">Blood</a> programming language, written in Blood.<br>As a desktop app, or in your terminal.</strong></p>

<p align="center"><a href="https://bloodthrall.pages.dev"><strong>bloodthrall.pages.dev</strong></a></p>

<p align="center">
  <a href="#bloodthrall-desktop"><strong>Desktop</strong></a> ·
  <a href="#bloodthrall-cli"><strong>CLI</strong></a> ·
  <a href="#desktop-and-cli-compared">Compared</a> ·
  <a href="#configuration">Configuration</a> ·
  <a href="#security">Security</a> ·
  <a href="CONTRIBUTING.md">Contributing</a> ·
  <a href="LICENSE">License</a> ·
  <a href="https://ko-fi.com/mitsurikan255">Support</a>
</p>

Bloodthrall turns a request in plain language into a working Blood project. It writes the code and its tests, presents every change for approval, runs the compiler and the test suite, and corrects the errors they report. It works with [OpenRouter](https://openrouter.ai), with the APIs of Anthropic, OpenAI, Google Gemini and [other providers](#model-providers), with local models through [Ollama](https://ollama.com) or [LM Studio](https://lmstudio.ai), and with any other OpenAI-compatible API. The model must support tool calling.

Blood is a recent language, and most models have little knowledge of it. Bloodthrall includes the official Blood skill and gives the model access to the compiler's own documentation.

## Choose your Bloodthrall

It is the same agent in two forms. Install either, or both: they share the projects, the saved sessions and the API keys.

<table>
<tr>
<td width="50%" valign="top">
<img src="docs/images/icon-desktop.svg" width="32" height="32" alt=""><br>
<b>Bloodthrall Desktop</b><br>
A native app: sessions in tabs, the changes next to the conversation, and themes.<br><br>
<a href="#bloodthrall-desktop"><b>Download Desktop →</b></a><br>
<sub>macOS on Apple Silicon, and Linux as a beta</sub>
</td>
<td width="50%" valign="top">
<img src="docs/images/icon-cli.svg" width="32" height="32" alt=""><br>
<b>Bloodthrall CLI</b><br>
The <code>bloodthrall</code> command, for working entirely in the terminal.<br><br>
<a href="#bloodthrall-cli"><b>Install the CLI →</b></a><br>
<sub>macOS on Apple Silicon, and Linux as a beta</sub>
</td>
</tr>
</table>

<p align="center">
  <img src="docs/images/desktop.png" alt="Bloodthrall Desktop: a session that wrote a tip calculator and tested it, with the changes of each file on the right and what the program prints below" width="100%">
</p>

> [!WARNING]
> Bloodthrall is at an early stage of development, as is Blood itself. Version 0.5.1 targets **Blood 0.0.30**.

## Features

<table>
<tr><td width="200"><b>Blood only</b></td><td>Creates and maintains projects written exclusively in Blood, including their tests.</td></tr>
<tr><td><b>Automatic verification</b></td><td>Runs <code>blood check</code> and <code>blood test</code> on changed projects. Failures are returned to the model for correction, up to five times per request.</td></tr>
<tr><td><b>Language reference</b></td><td>Includes the official Blood skill, with its reference and examples, and searches the compiler guide, the standard library and the package catalog.</td></tr>
<tr><td><b>Approval of changes</b></td><td>Shows a diff of each change and requests permission once or for the session. <code>/permissions</code> changes what is allowed without asking. <code>/undo</code> reverts the changes of the last request.</td></tr>
<tr><td><b>Plan and Build</b></td><td>In Plan, the agent reads, checks and proposes, and cannot change or run anything. Build carries the plan out.</td></tr>
<tr><td><b>Run</b></td><td>Runs the finished program with one button or with <code>/run</code>, in the same sandbox and without access to the API key.</td></tr>
<tr><td><b>Optional skills</b></td><td>Eight sets of instructions, such as writing the tests first or building web servers and programs with windows. They are included, off at first, and turned on with one click or one key.</td></tr>
<tr><td><b>Sandboxed execution</b></td><td>Runs in a sandbox, on macOS and on Linux, that restricts writing to the work folder, the application's own data and the lock files of Blood.</td></tr>
<tr><td><b>Protected credentials</b></td><td>Stores API keys in the macOS Keychain or in the keyring of the Linux desktop, never in files or environment variables. Each key is sent only to the provider it belongs to.</td></tr>
<tr><td><b>Model choice</b></td><td>Uses OpenRouter, a key of Anthropic, OpenAI, Google Gemini or nine other providers, a local model without a key or cost, or any OpenAI-compatible API. <code>/model</code> switches models, and Desktop can change to a model of another provider in the same conversation. It displays the cost of the conversation with OpenRouter, and an estimate with Anthropic. With OpenRouter, it requests only providers that, according to OpenRouter, do not collect user data.</td></tr>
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

## Installation

### Requirements

Both need:

- [Blood](https://blood-lang.org) 0.0.30. The installers offer to install it.
- One model provider: an [OpenRouter](https://openrouter.ai) account with available credit, an API key of [another provider](#model-providers), a local server such as [Ollama](https://ollama.com) or [LM Studio](https://lmstudio.ai), or another service with an OpenAI-compatible API

And one of these systems:

| System | Desktop | CLI | Also needed |
|---|---|---|---|
| macOS 15 or later, on Apple Silicon | Available | Available | The Xcode Command Line Tools: `xcode-select --install` |
| Linux with glibc 2.38 or later, such as Ubuntu 24.04, on x86_64 or ARM64 | [Beta](#desktop-on-linux) | Beta | Git, `bubblewrap` and Clang: version 16 or later on x86_64, and 18 or later on ARM64. On x86_64, a processor with AVX2. Debian and Ubuntu: `sudo apt install clang git bubblewrap` |
| Windows | No | Coming soon | |

### Bloodthrall Desktop

For macOS on Apple Silicon and, as a beta, for [Linux](#desktop-on-linux).

**With a command.** It verifies the download and places Bloodthrall in the Applications folder or, on Linux, in the menu of applications:

```bash
curl -fsSL https://raw.githubusercontent.com/MitsuriKan255/bloodthrall/main/install.sh | sh -s -- --desktop
```

**With a download, on macOS.** Get [**bloodthrall-desktop-macos-arm64.dmg**](https://github.com/MitsuriKan255/bloodthrall/releases/latest/download/bloodthrall-desktop-macos-arm64.dmg), open it and drag Bloodthrall to Applications. The app is not notarised by Apple, so macOS blocks the first opening of a copy downloaded with a browser. To allow it, try to open it once, and then choose **Open Anyway** in System Settings › Privacy & Security.

The app contains everything it uses from Bloodthrall, so the CLI is not needed. It does not add the `bloodthrall` command to the terminal.

### Desktop on Linux

It installs in the home folder, without root: the app in `~/.local/share/bloodthrall-desktop`, its entry in the menu of applications and the `bloodthrall-desktop` command in `~/.local/bin`. Besides what the table above says, it uses:

- A desktop with X11 or Wayland, and a Vulkan driver for the graphics card. Without a card, Mesa can draw with the processor.
- A keyring, such as the ones of GNOME and KDE, and `secret-tool` to store the keys. Without them, it only works with providers that need no key, such as Ollama.
- `zenity` or `kdialog` to choose the work folder, `notify-send` for the notifications and `xdg-open` to open folders and links. When one is missing, the window says so.

The installer lists what your system lacks. On Debian and Ubuntu, this is all of it:

```bash
sudo apt install clang git bubblewrap zenity libnotify-bin xdg-utils libsecret-tools gnome-keyring mesa-vulkan-drivers
```

What is different from macOS in this beta:

- It does not open a terminal: Run shows the command of a program that needs one, to copy it.
- It has no support for screen readers.
- Under Wayland, the input methods for languages such as Chinese or Japanese do not work.
- On GNOME with Wayland, the window goes through XWayland, because GNOME does not draw the title bar of a window like this one. With a fractional scale, it may look less sharp.
- It has been tested on Ubuntu 24.04 with a virtual screen: in a container on ARM64, and in WSL 2 on x86_64. It has not been tested yet with the screen and the graphics card of a real computer, nor on other distributions.

### Bloodthrall CLI

For macOS on Apple Silicon and for Linux. Download and install the latest release. Nothing is compiled:

```bash
curl -fsSL https://raw.githubusercontent.com/MitsuriKan255/bloodthrall/main/install.sh | sh
```

The installer verifies the signature and the checksum of the download, places the program in `~/.local/share/bloodthrall` and links the command into `~/.local/bin`. If that folder is not in your `PATH`, it shows how to add it. On Linux, the sandbox may need [one more step](#sandbox-on-linux).

Then start it:

```bash
bloodthrall
```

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

This step is the same for Desktop and for the CLI. Docker and other containers do not let it either, unless they are given more privileges.

### Build from source

Install Blood 0.0.30, if it is not already installed, and clone the repository:

```bash
curl -fsSL https://blood-lang.org/install.sh | sh -s -- --version 0.0.30
```

```bash
git clone https://github.com/MitsuriKan255/bloodthrall.git && cd bloodthrall
```

**CLI.** This builds the program in the cloned folder, which must be kept, and links the command into `~/.local/bin`:

```bash
./install.sh
```

**Desktop.** The one for Linux is built with Docker, with `scripts/release.sh linux`. On macOS, this builds the app in `.blood/desktop` and opens that folder. Drag Bloodthrall to Applications:

```bash
zsh scripts/desktop.sh && open .blood/desktop
```

## Getting started

### Desktop

The first time it opens, Bloodthrall Desktop offers a theme and then asks for the work folder, the model provider and its key, which it stores in the macOS Keychain or in the keyring of the Linux desktop. If the CLI is already set up, it uses the same settings and asks for nothing more.

Press `⌘N`, or `Ctrl+N` on Linux, for a session and describe the program you need, for example: `Create a tip calculator with tests`. The panel on the right shows what changes in each file.

The name of the model, under the text field, opens the list of models: the recent ones, and then those of each provider that has a key and of the local servers that are running. Choosing a model of another provider continues the same conversation with it.

To its left, **Build** opens the choice between [Build and Plan](#plan-and-build). When the project has a program, the **Run** button at the top [runs it](#running-a-program).

### CLI

The first time it runs, `bloodthrall` requests the settings it needs:

```text
BLOODTHRALL · the coding agent for the Blood language

1. Work folder
   Location for your projects. Bloodthrall can only modify files in this folder.
   Folder [~/Bloodthrall]:

2. Model provider
   1  OpenRouter      hundreds of models with one key, paid by use (recommended)
   2  Anthropic       Claude models, paid by use and apart from a Claude subscription
   3  OpenAI          GPT models, paid by use and apart from a ChatGPT subscription
   4  Google Gemini   Gemini models
   5  DeepSeek        DeepSeek models
   6  xAI             Grok models
   7  Mistral         Mistral models
   8  Groq            open models, answered fast
   9  Moonshot AI     Kimi models
  10  Z.ai            GLM models
  11  Cerebras        open models, answered fast
  12  Together AI     many open models
  13  Fireworks AI    many open models
  14  Ollama          models on this computer, without a key or cost
  15  LM Studio       models on this computer, without a key or cost
  16  Other           any service with an OpenAI-compatible API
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

## Desktop and CLI compared

Both run the same agent, in the same sandbox, with the same tools and limits.

| | Desktop | CLI |
|---|---|---|
| Systems | macOS, and Linux as a beta | macOS, and Linux as a beta |
| How it opens | From the Applications folder, or the menu of applications on Linux | `bloodthrall` in a terminal |
| Several sessions at once | In tabs | In several terminals |
| Several providers | In the same conversation, or one in each tab | One at a time |
| Changes | In a panel, next to the conversation | As diffs within the conversation |
| Running a program | In a panel or, on macOS, in Terminal | In the same terminal |
| Notifications | When a session needs approval or finishes | None |
| Appearance | 11 themes or your own colors, with fonts, sizes, spacing and corners | The Bloodthrall colors |
| Settings | In a window | With commands |
| "Always" permissions | Kept after closing it | Until it is closed |
| Providers, models, keys, work folder and saved sessions | Shared | Shared |

<p align="center">
  <img src="docs/images/desktop-themes.png" alt="The Appearance settings of Bloodthrall Desktop, with its themes and the three colors that can be changed" width="88%">
</p>

## Usage

### CLI commands

| Command | Description |
|---|---|
| `bloodthrall` | Start a conversation |
| `bloodthrall "prompt"` | Start with a request |
| `bloodthrall --continue` | Resume the last conversation |
| `bloodthrall run <project>` | [Run the program](#running-a-program) of a project |
| `bloodthrall provider [name]` | Show or change the [model provider](#model-providers), by name or address |
| `bloodthrall key [provider]` | Store or replace the key of the current provider, or of another one |
| `bloodthrall models <provider>` | Check the key of a provider and print its models, for other programs |
| `bloodthrall folder [path]` | Show or change the work folder |
| `bloodthrall --version` | Show the version |

### Slash commands

They work in both, except `/help` and `/exit`, which are only for the CLI. In Desktop, the list appears when you type `/`, and most of them are also in the window.

| Command | Description |
|---|---|
| `/help` | List the available commands |
| `/new`, `/clear` | Start a new conversation |
| `/model [name]` | Show, search or change the model |
| `/effort [level]` | Show or change how long the model thinks before it acts |
| `/plan [request]` | Change to [Plan](#plan-and-build), where nothing is changed or run |
| `/build [request]` | Change back to Build |
| `/run [arguments]` | [Run the program](#running-a-program) of the current project. The arguments are only for the CLI |
| `/project [name]` | Show or change the current project |
| `/resume` | Resume an earlier session |
| `/compact` | Summarise the conversation to reduce its length |
| `/init` | Generate the project's `AGENTS.md` |
| `/skills` | Show the [skills](#skills), and turn the optional ones on or off |
| `/permissions` | Show or change what is allowed without asking |
| `/learn [topic]` | Turn learning mode on or off, or request a lesson on a topic |
| `/migrate [version]` | Move the current project to the installed version of Blood |
| `/undo` | Revert the file changes of the last request |
| `/cost` | Show the cost of the session, exact or estimated |
| `/exit`, `/quit` | Close Bloodthrall |

### Keyboard in the CLI

| Key | Action |
|---|---|
| `Enter` | Send the request |
| `Shift+Enter` or `Ctrl+J` | Add a line |
| `Up` and `Down` | Bring back previous requests, or move between lines |
| `Tab` | Complete the selected command, or change between Build and Plan |
| `Page Up` and `Page Down` | Scroll the conversation |
| `Esc` | Stop the current operation |
| `Ctrl+C` | Stop the current operation, clear the text, or exit when there is neither |

The shortcuts of Desktop are in Settings › Shortcuts.

### Plan and Build

A session starts in **Build**, where the agent writes files and runs programs with your approval. In **Plan** it can read the project, search the documentation and check the code, and it answers with a plan. The limit does not depend on the model: in Plan, the tools that change or run something are not offered to it, and are refused if it asks for them, whatever `/permissions` allows.

Change between them with the button under the text field or `⌘P` (`Ctrl+P` on Linux) in Desktop, and with `Tab`, `/plan` or `/build` in the CLI. The mode is always in view and belongs to each session. When a plan is ready, **Build this plan** in Desktop, or `/build` followed by what to do, carries it out.

### Running a program

**Run** in Desktop, `⌘R` (`Ctrl+R` on Linux) and `/run` run the program of the current project, built first if it has changed. `bloodthrall run <project>` does the same from a terminal. The program runs in the sandbox of the agent and without the API key. It can use the internet, unless you turn that off in the [permissions](#internet-access-for-programs).

In Desktop, a panel shows what it prints and how it ends, and **Stop** ends it. Closing the session or the app ends it too. The panel does not send keys to the program: one that reads the keyboard has to be run with **Open in Terminal**, which is what Run does with programs made with Blood's terminal packages. On Linux, **Show its command** takes its place, and you run the command in your terminal.

## Configuration

### Model providers

In Desktop, add the keys in Settings › Provider and key, where a green mark shows the ones that have been verified, and choose the model in the list under the text field. In the CLI, run `bloodthrall provider`. Each provider keeps its own key and its own model.

When a conversation continues with a model of another provider, that provider receives the whole conversation. Opening the list of models, or those settings, contacts each provider that has a key, to verify it and to get its models.

| Provider | Command | Key | Cost |
|---|---|---|---|
| OpenRouter | `bloodthrall provider openrouter` | [Create one](https://openrouter.ai/settings/keys) | Rates of the selected model |
| Anthropic | `bloodthrall provider anthropic` | [Create one](https://platform.claude.com/settings/keys) | Rates of the selected model |
| OpenAI | `bloodthrall provider openai` | [Create one](https://platform.openai.com/settings/organization/api-keys) | Rates of the selected model |
| Google Gemini | `bloodthrall provider gemini` | [Create one](https://aistudio.google.com/apikey) | Rates of the selected model |
| DeepSeek | `bloodthrall provider deepseek` | [Create one](https://platform.deepseek.com/api_keys) | Rates of the selected model |
| xAI | `bloodthrall provider xai` | [Create one](https://console.x.ai/team/default/api-keys) | Rates of the selected model |
| Mistral | `bloodthrall provider mistral` | [Create one](https://console.mistral.ai/api-keys) | Rates of the selected model |
| Groq | `bloodthrall provider groq` | [Create one](https://console.groq.com/keys) | Rates of the selected model |
| Moonshot AI | `bloodthrall provider moonshot` | [Create one](https://platform.kimi.ai/console/api-keys) | Rates of the selected model |
| Z.ai | `bloodthrall provider zai` | [Create one](https://z.ai/manage-apikey/apikey-list) | Rates of the selected model |
| Cerebras | `bloodthrall provider cerebras` | [Create one](https://cloud.cerebras.ai) | Rates of the selected model |
| Together AI | `bloodthrall provider together` | [Create one](https://api.together.ai/settings/projects/~current/api-keys) | Rates of the selected model |
| Fireworks AI | `bloodthrall provider fireworks` | [Create one](https://app.fireworks.ai/settings/users/api-keys) | Rates of the selected model |
| Ollama | `bloodthrall provider ollama` | Not needed | None |
| LM Studio | `bloodthrall provider lmstudio` | Not needed | None |
| Other | `bloodthrall provider https://api.example.com/v1` | If the service requires it | Rates of the service |

An API key is billed by its provider and is separate from subscriptions such as Claude or ChatGPT.

Bloodthrall displays the cost of a conversation with two of them:

- **OpenRouter** reports the exact cost of each request.
- **Anthropic** reports only the tokens. Bloodthrall estimates the cost from them and from its own table of [Anthropic's prices](https://platform.claude.com/docs/en/about-claude/pricing), as of 2 January 2027, including the separate prices of the cache. An estimate is marked with `~`. It does not include taxes, discounts or surcharges, and the valid amount is the one Anthropic bills.

With the other providers, and with a Claude model that is not in the table, the cost is not known. When the cost of some requests is missing, the total says `at least`. This also happens when a request is stopped or cut halfway: with Anthropic, what the model had read is counted, but not what it had written. Conversations with a paid provider other than OpenRouter that were saved by version 0.5.0 or earlier have no cost for those requests.

Anthropic is used through its Messages API and OpenAI through its Responses API. The others use the Chat Completions format.

Addresses must use HTTPS. Plain HTTP is accepted only for the same computer and for private IPv4 addresses. Keys are never sent over plain HTTP to another computer.

Services differ in how closely they follow the OpenAI format. Please report any incompatibility.

### Model

With OpenRouter, the default model is **DeepSeek V4.1 Flash 1214** (`deepseek/deepseek-v4.1-flash-1214`). Run `/model` followed by part of a name to search for alternatives.

`/effort` shows the levels that the model accepts, from `none` to `max`, and `/effort default` returns to its usual one. More effort takes longer and usually costs more. The level is saved with the model. Some models do not offer a choice.

With any other provider, `/model` lists the available models. If the provider has only one, it is selected automatically. If it does not report the context size of the model, specify it in tokens: `/model name 65536`.

### Permissions

`/permissions` shows what Bloodthrall can do without asking. To change it, add a name and a level:

| Command | Applies to |
|---|---|
| `/permissions files <level>` | Creating and changing files |
| `/permissions run <level>` | Building, testing and running programs |
| `/permissions delete <level>` | Deleting files that `/undo` can restore |
| `/permissions reset` | All of them ask again |

The levels are `ask`, `allow` for the current session, and `always` until Bloodthrall is closed. In Desktop, they are in Settings › Permissions, and "Always" is kept after closing it. Adding packages, changing `package.blood` or `AGENTS.md`, and deleting a file that cannot be restored always require approval.

#### Internet access for programs

The programs that Bloodthrall builds, tests and runs can connect to the internet, and so can the ones you open with Run. To turn that off, use **Internet access for programs** in Settings › Permissions, or the CLI:

```bash
bloodthrall internet off
```

`bloodthrall internet on` turns it on again, and `/permissions` shows how it is in the session. The setting is shared by the CLI and Desktop, and it is kept where neither the agent nor a program can change it. It applies to Run at once, and to a session when it is opened: Desktop offers to reopen the one in front.

With it off:

- The agent still talks to the model, and **what it reads is still sent to the provider**, including what a program prints.
- Packages that were downloaded before still work. A new one cannot be downloaded, and the agent says so.
- On macOS, programs can still connect to this Mac, for example to a local database. If one of those services goes out to the internet by itself, such as a proxy, a program can use it.
- On Linux, each program has a network of its own with nothing else in it, so it cannot reach the other services of the computer either. This needs a system that lets `bubblewrap` create a sandbox inside another. Where that is not possible, Bloodthrall says so and does not turn it off.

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

These three are always on. There are also optional ones, off until you turn them on in Settings › Skills, or with `/skills` in the CLI:

| Optional skill | Purpose | Origin |
|---|---|---|
| `design-first` | Agrees on what to build before writing code | Superpowers |
| `write-plan` | Divides the work into small steps, each with its test | Superpowers |
| `test-first` | Writes each test before the code, and sees it fail | Superpowers |
| `root-cause` | Finds why something fails before changing it | Superpowers |
| `windows` | Programs with windows, with Blood's `ui` package | Bloodthrall |
| `terminal-programs` | Interactive programs for the terminal, with Blood's `tui` package | Bloodthrall |
| `web-servers` | Web servers and JSON APIs, with Blood's `http` package | Bloodthrall |
| `performance` | Measures before and after each change to make a program faster | Bloodthrall |

They are part of the program: nothing is downloaded, and they give the agent no permission it did not have. A change applies from the next message, in every open session. Before each release, a test checks that the tools, documentation topics and names they mention exist, and compiles and tests the example of each of the last four.

The three above are copied to `~/.bloodthrall/skills` on first run, where they can be edited. To add a skill, create `~/.bloodthrall/skills/<name>/SKILL.md` with a `name` and a `description` in its front matter. When the `blood` skill is replaced, the previous copy is kept in `~/.bloodthrall/skills/.replaced`.

## Security

The model has no shell access. It is limited to twelve tools that cover files, the Blood compiler, documentation and skills. Every file path is validated, and the application runs in a sandbox: on macOS, `sandbox-exec` with the policy defined in [`share/sandbox.sb`](share/sandbox.sb); on Linux, `bubblewrap` with the one defined in [`share/sandbox-linux`](share/sandbox-linux). Programs built and run by Bloodthrall inherit it, including the ones you run with Run:

- **Writing** is limited to the work folder, `~/.bloodthrall` and the folder in `/tmp` where Blood keeps its lock files. Instruction files and skills in those locations are read-only.
- **Reading** within the home folder is limited to those locations, the Blood installation and Bloodthrall itself. `.env` files cannot be read.
- **Access** to the Keychain or the keyring, the clipboard, SSH, other applications and the services that listen on a file, such as Docker, is denied. Linux has an exception, described below.

### Limitations

- A generated program can connect to the internet once its execution is approved, unless you [turn that off](#internet-access-for-programs). Review its code first.
- Requests, and the files read by the model, are sent to the chosen provider and, with OpenRouter, to the provider of the selected model. With a local server, they do not leave the computer. The setting against data collection applies to OpenRouter only.
- On Linux, `.env` files are protected if they existed when Bloodthrall started. Ones created later, by you or by a generated program, can be read until the next start. `AGENTS.md` and `memory.md` lose their protection until then if an editor replaces the file instead of writing to it.
- A generated program can reach services of the same computer that listen on the network. On Linux, it can also reach the ones on an abstract socket, which includes the X11 display of most desktops. Turning off internet access closes both on Linux, and neither on macOS.
- The project has not undergone an independent security review.

See [SECURITY.md](SECURITY.md) for the security policy and instructions for reporting vulnerabilities. To look for weaknesses yourself, follow the [security review guide](docs/security-review.md): it needs no API key.

## Updating

Bloodthrall looks for a new version when it opens and, while Desktop stays open, every six hours. It downloads and installs nothing until you ask for it. Settings, sessions and keys are kept.

**Desktop.** When there is a new version, **Update to** and its number appear at the top right. The button opens Settings › Updates, which shows what is new and installs it. Bloodthrall waits for the agent and for the programs of Run to finish, opens again and recovers the sessions that were open.

**CLI.** A line at the start says that there is a new version. To see what is new and install it, close the conversation and type:

```bash
bloodthrall update
```

If the new version needs another version of Blood, both say so before they install it. When an update cannot be completed, the installed version stays as it was.

To stop it from looking by itself, turn off **Check for updates automatically** in Settings › Updates, or type `bloodthrall update automatic off`. Looking for a version shows your IP address to GitHub, where the releases are, and sends nothing of your projects.

**By hand.** Version 0.5.1 and earlier do not update from inside. Run the [installation command](#installation) of the version you use again, or download the new `.dmg` and replace the app. The same applies if Desktop says that it has no permission to replace itself.

**Built from source.** Bloodthrall does not change a cloned folder. Run `git pull` in it, and then build it again.

### Signature

An update is installed only if the list of its files, which includes its version, is signed with a key that is not on GitHub. The public half of that key is part of the program that you already have, so access to the GitHub account is not enough to publish an update that it accepts. It also refuses a version that is the same as the installed one, or earlier. The check uses the `openssl` of the system. Without it, nothing is installed.

## Uninstalling

**Desktop.** On macOS, move Bloodthrall from Applications to the Trash. On Linux:

```bash
rm -r ~/.local/share/bloodthrall-desktop ~/.local/bin/bloodthrall-desktop ~/.local/share/applications/bloodthrall.desktop
```

**CLI.** Remove the command, and the program in `~/.local/share/bloodthrall` or in the cloned folder:

```bash
rm ~/.local/bin/bloodthrall
```

**Shared data.** If you keep neither, remove the stored keys. On macOS, this command removes one key each time it is run:

```bash
security delete-generic-password -s bloodthrall
```

On Linux, this one removes all of them:

```bash
secret-tool clear service bloodthrall
```

Then delete `~/.bloodthrall` (sessions, skills and settings) and `~/.config/bloodthrall` (provider, work folder, updates, and the appearance and recent models of Desktop). The projects in the work folder are not affected.

## Development

| Path | Contents |
|---|---|
| `bin/` | Launcher: initial setup, provider, credentials and sandbox |
| `src/` | Application source and unit tests |
| `share/` | Sandbox policy, skills and default instruction files |
| `tests/` | End-to-end tests against simulated model servers |
| `desktop/` | Bloodthrall Desktop: source, unit tests and window tests |
| `scripts/` | Preparation and signature of release files, and preparation of Bloodthrall Desktop |
| `site/` | Website |
| `docs/` | Security review guide, and the images used in this document with the script that generates them |

Run the unit tests and static checks:

```bash
blood check && blood test && blood lint
```

Run the end-to-end tests:

```bash
blood build --release && python3 tests/run.py
```

After a change to the optional skills, check them:

```bash
python3 tests/skills.py
```

The tests require no API key and incur no cost. See [CONTRIBUTING.md](CONTRIBUTING.md) for the contribution process.

### Window of Bloodthrall Desktop

`desktop/` is a Blood package of its own, which opens the program of the CLI as its engine, one for each tab. Run its checks in that folder. The tests of the window open it on the screen, against a simulated server:

```bash
zsh scripts/desktop.sh && python3 desktop/tests/window.py .blood/desktop/Bloodthrall.app/Contents/MacOS/Bloodthrall
```

On Linux, they run in a container with a screen in memory, from a Mac with Docker:

```bash
zsh scripts/release.sh linux-arm64 && desktop/tests/linux.sh linux-arm64
```

## Support the project

Bloodthrall is free and open source. If you find it useful, you can support its development on [Ko-fi](https://ko-fi.com/mitsurikan255).

## License

Bloodthrall is created by [MitsuriKan255](https://github.com/MitsuriKan255) and released under the [MIT License](LICENSE). Any copy or substantial part of the code must keep its copyright notice.

The license does not cover the name or the logo. Modified versions must use their own: see [Name and logo](TRADEMARKS.md).

The optional skills `design-first`, `write-plan`, `test-first` and `root-cause` are adapted from [Superpowers](https://github.com/obra/superpowers), Copyright (c) 2025 Jesse Vincent, under its [MIT License](share/catalog/SUPERPOWERS-LICENSE.txt).

The `blood` skill is part of the Blood project, Copyright (c) 2026 Anomaly, and is distributed under its own [MIT License](share/skills/blood/LICENSE). Bloodthrall is an independent project and is not affiliated with or endorsed by Anomaly or any of the model providers it works with. The logos of the providers in Desktop belong to their owners and only identify each service; their drawings come from [Lobe Icons](https://github.com/lobehub/lobe-icons), under its [MIT License](desktop/logos/LICENSE). Prebuilt releases include the licenses of the components they contain in their `licenses` folder.
