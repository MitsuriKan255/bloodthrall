---
name: review
description: Reviews a Blood project or file and reports only real bugs, with file and line, without editing anything. Use for "review", "find bugs" or "is this right?".
---

# Review without touching anything

Read only. Do not edit files, add packages, or run commands that change something. `blood check` and `blood lint` are fine.

1. Decide what to review: the file or folder the user named, or else the current project. If there is none, ask which one.
2. Never open `.env` files or `*.rtf` key files.
3. Read enough of the surrounding code to know how the reviewed part is used.
4. Look for things that break: wrong logic, missing cases (empty, zero, missing, not found), errors swallowed with `??` or a catch-all, files or connections left open, races between tasks, wrong units or indexes, overflow traps, data loss, security holes.
5. Before reporting a bug, try to prove yourself wrong: name the exact input or state that makes it fail, and check that nothing elsewhere already prevents it. If you cannot name one, leave it out.

Do not report style, naming, formatting, missing comments or "could be cleaner".

## Answer

In the user's language, worst first, five at most:

`file:line` - what fails, with which input, and the fix in one sentence.

If you are not sure about one, say so in that line. If there are no bugs, say so in one sentence and do not invent any. End with what you did not check. Offer to fix them, but wait for a yes.
