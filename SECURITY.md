# Security

## Reporting a problem

Report it in private with **Security → Report a vulnerability** on GitHub, not in a public issue. Say how to reproduce it and what it lets someone do. Never include a real key.

Only the latest version gets fixes.

## What counts

Bloody Code runs code written by a model, so it treats the model, the files it reads and the programs it builds as untrusted. These are security problems:

- Writing outside the work folder and `~/.bloody-code`, or reading the parts of the home folder that [`share/sandbox.sb`](share/sandbox.sb) closes.
- Getting the OpenRouter key out of the Keychain, or seeing it in a file, a log, a session or the screen.
- Changing or running something without the permission that the program should ask for.
- Text from a model or a file that controls the terminal.

## Known limits

- The sandbox does not block the network: a program that you allow to run can connect to the internet.
- `sandbox-exec` is marked as deprecated by Apple, although macOS still includes it.
- Programs can read what is outside your home folder, such as system files.
- The tests include attacks on all of the above, but there has been no independent security review.
