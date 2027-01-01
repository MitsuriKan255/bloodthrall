# Bloodthrall

A terminal coding agent for the Blood language, written in Blood 0.0.30. The interface, code, comments and tests are in English. Use a professional tone in documentation and interface text.

## Commands

- `blood check`, `blood test`, `blood lint`: after every edit.
- `blood build --release`: makes `./bloodthrall`, which is what the `bloodthrall` command opens.
- `python3 tests/run.py [case…]`: the real program in its sandbox against a fake OpenRouter, or a fake local server, on this computer. Requires a release build. Incurs no cost.
- `python3 docs/images/make.py`: generates the README images from the real program.
- `scripts/release.sh`: prepares the files of a release in `.blood/release`. Publishes nothing. Needs Docker for the ones of Linux. The version is in `package.blood` and `src/types.blood`.
- `blood guide <topic>` and `blood map --sig '<pattern>'` for syntax and signatures. Do not trust memory: the language changes. `share/skills/blood` has the official skill.

## Parts

- `bin/bloodthrall`: the command. Asks for the folder, the provider and the key the first time, then opens the program in its sandbox.
- `src/main.blood`: start, arguments, key, and the three threads (screen, animation, worker).
- `src/agent.blood`: the conversation loop, slash commands, limits, and the check and test it always runs.
- `src/server.blood`: which addresses are accepted, and which of them may get a key.
- `src/migrate.blood`: `/migrate`.
- `src/openrouter.blood`: the only place that talks to the network. It serves every provider; what is only for OpenRouter checks `openrouter`.
- `src/tools.blood`, `src/paths.blood`, `src/diff.blood`, `src/privacy.blood`: the tools of the model and their restrictions.
- `src/screen.blood`, `src/markdown.blood`, `src/art.blood`: rendering.
- `src/store.blood`, `src/prompt.blood`: sessions, settings, skills and instructions.
- `src/types.blood`: shared types and services.
- `site/`: the website, static files without a build step. The footer is the same in every page. `privacy.html` and `terms.html` have to match what the program and the site do: change them, with their date, when a change affects data, costs or the license. `.well-known/security.txt` expires at the end of 2027. `wrangler pages deploy --branch main` publishes it, with the settings in `wrangler.jsonc`. `data-release` in `index.html` is `soon` until the repository is public, and then `open`; from then on, publish it with a copy of `install.sh` next to it.
- `share/`: the sandbox rules (`sandbox.sb` on macOS, `sandbox-linux` on Linux), and the skills, memory and folder rules copied on first run.

## Rules

- The key goes from the Keychain, or the keyring of a Linux desktop, to the program through a pipe (file descriptor 3). Never put it in a file, the environment, an argument, a log or the screen.
- Each key belongs to one provider and is never sent to another. The chosen provider is stored where the sandbox cannot write.
- Every path from the model goes through `locate`. Every tool result and model text is cleaned before it is drawn.
- A change to `src/tools.blood`, `src/paths.blood`, `src/server.blood`, `src/openrouter.blood`, `bin/`, `install.sh` `share/sandbox.sb` or `share/sandbox-linux` needs its attack case in `tests/run.py`.
- Tests never use the real OpenRouter, a real key or `~/.bloodthrall`.
- Do not change the design of the start screen unless requested.
- `share/skills/blood` is a copy of Blood's own skill: do not edit it. Replace it whole when the version of Blood changes, with its `.version`.
