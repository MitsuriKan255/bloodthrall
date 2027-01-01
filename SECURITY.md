# Security policy

## Supported versions

Security fixes are provided for the latest version only.

## Reporting a vulnerability

Report vulnerabilities privately through **Security → Report a vulnerability** on GitHub. Do not open a public issue. Include the steps to reproduce the problem and its impact. Never include valid credentials.

## Scope

Bloodthrall treats the model, the files it reads and the programs it builds as untrusted. The following are considered vulnerabilities:

- Writing outside the work folder, `~/.bloodthrall` and the lock folder of Blood in `/tmp`, or reading locations restricted by [`share/sandbox.sb`](share/sandbox.sb).
- Disclosure of a key through files, logs, saved sessions or the screen, or sending it to a provider other than its own.
- Changing the configured provider from inside the sandbox.
- Modifying files or executing code without the required approval.
- Control of the terminal through text produced by a model or read from a file.

## Known limitations

- The sandbox does not restrict network access. An approved program can connect to the internet.
- Files outside the home folder, such as system files, can be read.
- Prebuilt releases are not notarised by Apple. The checksum verified by the installer detects damaged downloads; it does not protect against a compromised repository.
- The sandbox relies on `sandbox-exec`, which Apple has deprecated but still includes in macOS.
- The test suite includes attacks on the restrictions above. No independent security review has been carried out.
