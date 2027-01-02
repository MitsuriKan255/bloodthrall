# Security policy

## Supported versions

Security fixes are provided for the latest version only.

## Reporting a vulnerability

Report vulnerabilities privately through **Security → Report a vulnerability** on GitHub. Do not open a public issue. Include the steps to reproduce the problem and its impact. Never include valid credentials.

## Scope

Bloodthrall treats the model, the files it reads and the programs it builds as untrusted. The following are considered vulnerabilities:

- Writing outside the work folder, `~/.bloodthrall` and the lock folder of Blood in `/tmp`, or reading locations restricted by [`share/sandbox.sb`](share/sandbox.sb) or [`share/sandbox-linux`](share/sandbox-linux).
- Disclosure of a key through files, logs, saved sessions or the screen, or sending it to a provider other than its own.
- Changing the configured provider, the internet access of programs or anything about updates from inside the sandbox.
- An update that is installed without the signature of the author, or without being asked for, or that is not later than the installed version.
- A program that connects to another computer while internet access for programs is off.
- Modifying files or executing code without the required approval.
- Control of the terminal, or of the window of Bloodthrall Desktop, through text produced by a model or read from a file.

## Known limitations

- The window of Bloodthrall Desktop runs outside the sandbox. The agent, its tools and the programs it builds run inside, as in the CLI.
- An approved program can connect to the internet, unless **Internet access for programs** is off. Even then, what the agent reads is sent to the provider, including what a program prints.
- With internet access off on macOS, a program can still connect to the services of the same computer. One that goes out by itself, such as a proxy or a local server with that function, can be used to send data.
- Files outside the home folder, such as system files, can be read.
- Prebuilt releases are not notarised by Apple.
- The signature protects the updates of a copy that is already installed. It does not protect the first installation from a compromised repository, because the installer and its public key come from there. Neither can it tell that a newer version exists if the server hides it.
- Whoever obtains the signing key and its password can sign an update, and there is no way to revoke the key from inside: a new one has to be installed by hand.
- On Linux, `.env` and `.rtf` files created after the start can be read, and a file of instructions that an editor replaces is not protected again until the next start.
- Services of the same computer that listen on the network can be reached. On Linux, so can the ones on an abstract socket, such as the X11 display of most desktops. With internet access for programs off, neither can be reached on Linux.
- On macOS, the sandbox relies on `sandbox-exec`, which Apple has deprecated but still includes in macOS.
- The test suite includes attacks on the restrictions above. No independent security review has been carried out. The [security review guide](docs/security-review.md) explains how to do one, or part of one.
