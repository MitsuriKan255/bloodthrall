---
name: privacy
description: Checks a project for keys, emails, home paths and other personal data before sharing or publishing it, without showing the values. Use for "privacy", "can I publish this", "look for keys" or "is this safe to share".
---

# Privacy check before sharing

Read only. Do not edit, delete or publish anything.

1. Run the `privacy_scan` tool on the project. It hides every value, so its output is safe to read. If it is refused or fails, STOP and say so. Do not check the files by hand instead, because that would show the keys.
2. Never print a secret. Do not open the lines it marks as SECRET, do not search for them, and never open `.env` or `*.rtf` files. The type, file and line are enough. An AI provider key under 40 characters inside a tests file is almost always invented: list it as "looks like a test value", not as a must fix.
3. For POSSIBLE and PERSONAL results you may open the file to see whether it is a real value or an example.
4. Check by name what the scanner cannot judge: photos, databases, logs, exports, chats or backups that should not be shared.

## Answer

In the user's language, short:

- **Verdict:** ready to share, or not yet.
- **Must fix:** `file:line` and the type, never the value.
- **Worth a look:** personal data that may be there on purpose.
- **Not checked:** what the scanner skipped, and that photos and binary files were not opened.

If a real key was ever committed or shared, say that it must be replaced with a new one: deleting it from the code is not enough. A clean result means nothing was found, not a guarantee. Offer to fix it, but wait for a yes.
