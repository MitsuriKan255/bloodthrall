---
name: write-plan
description: Writes a plan of small, tested steps for work with several parts, and then follows it. Use when what to build is clear and it takes more than a couple of changes.
source: Adapted from Superpowers 7.1.0 by Jesse Vincent
license: MIT
---

# Write a plan, then follow it

Write for somebody who knows Blood and has never seen this project. What they cannot guess is what you decided: which files, which names and which tests.

## Before writing it

1. Read the files that will change with `read_file`. Look up with `blood_docs` every signature the plan depends on, so that no step rests on a guess.
2. If the request holds several programs that do not need each other, say so and plan them one by one.
3. Decide the files first. Each one has one responsibility. In a project that already exists, follow its ways.

## The plan

Start with the goal in one sentence, the files with what each one is for, and the rules that hold for everything (packages, names, limits), copied from what the user said.

Then the tasks, in order. A task is the smallest change that can be tested by itself, and it has:

- **Files:** the ones it creates and the ones it changes.
- **Gives:** the exact functions and types that later tasks use, with their signatures.
- **Test:** its name and what it checks, with real values.
- **Done when:** which of `blood` `check` and `test` has to pass, and what the user can see.

Leave out anything that decides nothing: "handle errors", "add validation", "to be defined". Say which error and what happens. Leave out the bodies of the functions too: a plan longer than the program is the program.

## Before showing it

Read the request again and check that every part of it has a task, that the names match from one task to the next, and that the three inputs most likely to break it (empty, too big, missing) have a test.

Show the plan and ask whether it is what they want. Offer to save it in the project as `docs/plan.md` with a `- [ ]` for each task.

## Following it

One task at a time: the test, then the code, then `blood` `check` and `test`. Mark it as done in `docs/plan.md` only when they pass. If something turns out different from the plan, stop, say what and why, and change the plan before going on.
