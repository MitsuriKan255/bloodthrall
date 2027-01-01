# Contributing

Bug reports, suggestions and pull requests are welcome.

## Reporting issues

Include the steps to reproduce the issue, the expected and actual results, whether it happened in Desktop or in the CLI, the version of each (`blood --version`, and `bloodthrall --version` or Settings › About), together with the name and version of your system. Remove credentials and personal data before submitting. Security vulnerabilities must be reported as described in [SECURITY.md](SECURITY.md).

## Submitting changes

1. Install the requirements listed in the [README](README.md#requirements).
2. Implement the change and add tests for the affected behaviour. The interface, code, comments and tests are written in English.
3. Run all checks. They use temporary folders and simulated model servers, require no API key and incur no cost:

   ```bash
   blood check && blood test && blood lint
   ```

   ```bash
   blood build --release && python3 tests/run.py
   ```

   After a change to `desktop/`, run the first command in that folder too, and the [tests of the window](README.md#window-of-bloodthrall-desktop).

   To run a single end-to-end case, pass its name: `python3 tests/run.py errors`.
4. Open a pull request that describes the change and its effect on users.

## Guidelines

- [AGENTS.md](AGENTS.md) describes the structure of the code and the rules that apply to it.
- Changes to `src/tools.blood`, `src/paths.blood`, `src/server.blood`, `src/openrouter.blood`, `bin/`, `install.sh`, `share/sandbox.sb`, `share/sandbox-linux` or `share/desktop-linux` affect the security of the application and require a corresponding attack case in `tests/run.py`.
- Changes to the interface require the README images to be regenerated with `python3 docs/images/make.py`, and the one of Desktop with `python3 docs/images/desktop.py <program of the app>`.
- Contributions are accepted under the [MIT License](LICENSE).
