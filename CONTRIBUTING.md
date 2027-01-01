# Contributing

Bug reports, ideas and pull requests are welcome.

## Reporting a bug

Say what you typed, what you expected and what happened, with your macOS version, `blood --version` and `bloody-code --version`. Remove keys and personal data from what you paste. For a security problem, follow [SECURITY.md](SECURITY.md) instead.

## Changing the code

1. Install Blood 0.0.30 and the Xcode Command Line Tools, as in the [README](README.md#quick-install).
2. Make the change, with a `test` for the behaviour that matters. Everything is in English: interface, code, comments and tests.
3. Run everything. It uses temporary folders and a fake OpenRouter, so it needs no key and costs nothing:

   ```bash
   blood check && blood test && blood lint
   ```

   ```bash
   blood build --release && python3 tests/run.py
   ```

   `python3 tests/run.py errors` runs one case by name.
4. Open a pull request that says what changes for the person using it.

[AGENTS.md](AGENTS.md) explains what each file does and the rules that must not be broken. It is for coding agents, and it is just as useful for people.

## Good to know

- A change in `src/tools.blood`, `src/paths.blood`, `src/openrouter.blood`, `bin/` or `share/sandbox.sb` touches the safety of whoever uses the program: add a case that attacks it to `tests/run.py`.
- If the interface changes, draw the pictures of the README again with `python3 docs/images/make.py`.
- Contributions are published under the [MIT License](LICENSE).
