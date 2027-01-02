# Bloodthrall

A coding agent for the Blood language, written in Blood 0.0.30. It comes in two products that share the engine, the settings, the keys and the sessions: **Bloodthrall CLI** (the `bloodthrall` command, macOS and Linux) and **Bloodthrall Desktop** (the window, for macOS and, as a beta, for Linux). Use these names, and say which one a text is about. The interface, code, comments and tests are in English. Use a professional tone in documentation and interface text.

## Commands

- `blood check`, `blood test`, `blood lint`: after every edit.
- `blood build --release`: makes `./bloodthrall`, which is what the `bloodthrall` command opens.
- `python3 tests/run.py [case…]`: the real program in its sandbox against a fake OpenRouter, Anthropic, OpenAI or local server on this computer (`tests/server.py`). Requires a release build. Incurs no cost.
- `python3 tests/skills.py`: the optional skills: their license, what they mention and their examples, with the real compiler. Run it after changing one or the version of Blood.
- `zsh scripts/desktop.sh`: builds both programs and makes `.blood/desktop/Bloodthrall.app` and its disk image. macOS only. Publishes and installs nothing.
- In `desktop/`, which is a package of its own: the same `blood check`, `blood test` and `blood lint`.
- `python3 desktop/tests/window.py <program of the app> [case…]`: the window against the real engine and a fake server. It opens windows, so it needs a screen. `SHOTS=<folder>` keeps the screenshots. Incurs no cost.
- `desktop/tests/linux.sh <linux-arm64|linux-x86_64> [folder]`: the tests of `tests/run.py` and of the window on Linux, in a container without network and with a screen in memory. Needs Docker and `scripts/release.sh linux`. The folder keeps the screenshots. An emulated processor has no filter of system calls and cannot use `blood run`: there, the cases that need them are left out. Test x86_64 on a real one, such as WSL 2, before a release.
- `python3 desktop/logos/make.py`: builds `desktop/icons.ttf`, the font with the logos of the providers, from the drawings of that folder, and the symbols of the interface for Linux, from `symbols.py`. Run it after changing one.
- `python3 docs/images/make.py`: generates the README images from the real program. `python3 docs/images/desktop.py <program of the app>` takes the one of Desktop, also for the website.
- `install.sh`: installs the CLI, or Desktop with `--desktop`. `BLOODTHRALL_RELEASE` and `BLOODTHRALL_APPLICATIONS` are only for its tests.
- `scripts/release.sh`: prepares the files of a release in `.blood/release` and signs them with `scripts/sign.sh`. Publishes nothing. Needs Docker for the ones of Linux, and with `linux`, `linux-arm64` or `linux-x86_64` it only makes those. The version is in `package.blood`, `desktop/package.blood` and `src/types.blood`.
- `scripts/sign.sh <folder>`: writes and signs the list of the files of a release. It needs the key, which is outside the repository, and its password: only the author runs it. `NOTES.txt` has what is new, in plain letters, and its first line has to name the version of `package.blood`.
- `blood guide <topic>` and `blood map --sig '<pattern>'` for syntax and signatures. Do not trust memory: the language changes. `share/skills/blood` has the official skill.

## Parts

- `bin/bloodthrall`: the command. Asks for the folder, the provider and the key the first time, then opens the program in its sandbox. `--app --provider <id or address>` opens the engine with one provider without changing the default, `models <id or address>` verifies its key and prints its models, and `key [provider]` saves the key of any of them. `update` installs a new version, and its orders `automatic on|off`, `check`, `get <version>` and `restart` are for the window. `run [--terminal] [--] <project>` runs a program in the same sandbox, without provider or key. `internet [on|off]` decides whether programs have internet.
- `src/main.blood`: start, arguments, key, and the three threads (screen, animation, worker).
- `src/app.blood`: `--app`, the engine of the desktop window: JSON lines on standard input and output instead of a screen.
- `src/agent.blood`: the conversation loop, slash commands, limits, and the check and test it always runs.
- `src/server.blood`: the list of known providers, which addresses are accepted, and which of them may get a key. The launcher and the window take the list from here (`--providers` and `bloodthrall status`): do not repeat it anywhere else.
- `src/migrate.blood`: `/migrate`.
- `src/openrouter.blood`: the only place that talks to the network. It serves every provider; what is only for OpenRouter checks `openrouter`.
- `src/wire.blood`: the conversation in the formats of Anthropic (Messages) and OpenAI (Responses), and back. The signed or encrypted thinking of a model goes back unchanged, and only to the model that wrote it.
- `src/prices.blood`: the prices of the models of Anthropic, which does not report costs, and the estimate of each request. It is the only table of prices. When one changes, or a model comes out, check it at the address written there and change the date, also in the README. Nothing is downloaded.
- `src/tools.blood`, `src/paths.blood`, `src/diff.blood`, `src/privacy.blood`: the tools of the model and their restrictions.
- `src/screen.blood`, `src/markdown.blood`, `src/art.blood`: rendering.
- `src/store.blood`, `src/prompt.blood`: sessions, settings, skills and instructions.
- `src/types.blood`: shared types and services.
- `desktop/`: the window. It opens one `bloodthrall --app` for each tab, draws what it says and passes on what the user says. `state.blood` holds the state and what each message does to it, `said.blood` reads the lines of the engine, `catalog.blood` has the models of each provider, the state of its key, the recent ones and the change of provider in a conversation, `session.blood`, `settings.blood` and `looks.blood` (appearance and welcome) draw, `skin.blood` turns the three colors of a theme into all the others and keeps them readable, `runs.blood` has the program that Run opens and its panel, `system.blood` has everything that changes from macOS to Linux (names, shortcuts, fonts, symbols, and the orders for the desktop), `updates.blood` has the button and the section of the updates, and `main.blood` has the loop and the processes. `linux/` has what only goes in the package for Linux.
- `site/`: the website, static files without a build step. The footer is the same in every page. `privacy.html` and `terms.html` have to match what the program and the site do: change them, with their date, when a change affects data, costs or the license. `.well-known/security.txt` expires at the end of 2027. `wrangler pages deploy --branch main` publishes it, with the settings in `wrangler.jsonc`. Publish it with a copy of `install.sh` next to it.
- `share/`: the sandbox rules (`sandbox.sb` on macOS, `sandbox-linux` on Linux), `desktop-linux` (what the window asks the desktop of Linux for, through `bloodthrall desktop`), the skills, memory and folder rules copied on first run, and `catalog/`, the optional skills, which are read from there and never copied.

## Rules

- The key goes from the Keychain, or the keyring of a Linux desktop, to the program through a pipe (file descriptor 3). Never put it in a file, the environment, an argument, a log or the screen.
- The window is outside the sandbox: it has no network, runs only the launcher, opens only folders and its own links, and never writes what a model wrote. Whatever a model can cause belongs in the engine.
- In `desktop/`, colors, fonts, corners and spaces always come from the `Skin` that each function receives, never from a fixed value. The original theme keeps its exact colors.
- In `desktop/`, write shortcuts as on a Mac (`⌘N`): `keys` changes them on Linux. Every SF Symbol that the window uses needs its drawing in `desktop/logos/symbols.py` and its name in `SYMBOLS`, in the same order; without it, Linux shows a dot.
- `BLOODTHRALL_BIN` (the launcher to open) and `BLOODTHRALL_DRIVE` (orders that move the window, in `desktop/src/drive.blood`) are only for the tests of the window.
- In Plan, the engine offers the model only the tools of `PLAN_TOOLS` and refuses the rest in `dispatch`. A new tool is not for Plan unless it changes and runs nothing. The instructions of the model are not the limit.
- Run is an action of the user, never of the model. The window runs projects only through `bloodthrall run`, which checks the name inside the sandbox.
- With internet off for programs, only the engine connects outside. On macOS `sandbox.sb` decides it by the path of its executable, so nothing else may run that file, and the services of the system go in a closed list: add one only after checking that it does not connect for others. On Linux the engine opens every program through `command_in`, in a second sandbox (`sandbox-linux --offline`). A system where it cannot be guaranteed refuses to turn it off.
- Which optional skills are on is a setting that the sandbox can write, so it only chooses among the ones of `share/catalog`. Do not say that a skill is verified beyond what `tests/skills.py` checks.
- Each key belongs to one provider and is never sent to another. One program has one provider and one key: to change the provider of a conversation, the window opens another program, which resumes the session. The chosen provider is stored where the sandbox cannot write.
- Updates are looked for, checked and installed only by the launcher, with `install.sh`. The window has no network and only asks for them. What decides about them is in `~/.config/bloodthrall/updates`, never where the sandbox can write, and nothing is downloaded until the user asks for it.
- `release_key` in `install.sh` is the public half of the signing key. While it is empty, no copy updates itself. Never write the private one, or a made-up one, in the repository: the tests make theirs each time and throw it away.
- The provider of each session is kept in `desktop.json`, outside the sandbox. Never take it from a file that the sandbox can write.
- A cost is never shown as complete or exact when it is not: what was worked out here is `estimated`, and what lacks a request is `partial`. The engine decides both, and the screen and the window only show them.
- The logos of the providers belong to their owners (`TRADEMARKS.md`). Do not redraw them, change their shape or use them for anything else than naming the service.
- `BLOODTHRALL_FAKE_PROVIDER` makes a server on this computer be treated as a known provider. Only for the tests.
- Every path from the model goes through `locate`. Every tool result and model text is cleaned before it is drawn.
- A change to `src/tools.blood`, `src/paths.blood`, `src/server.blood`, `src/openrouter.blood`, `bin/`, `install.sh` `share/sandbox.sb`, `share/sandbox-linux` or `share/desktop-linux` needs its attack case in `tests/run.py`.
- Tests never use the real OpenRouter, a real key or `~/.bloodthrall`.
- Do not change the design of the start screen unless requested.
- `share/skills/blood` is a copy of Blood's own skill: do not edit it. Replace it whole when the version of Blood changes, with its `.version`.
