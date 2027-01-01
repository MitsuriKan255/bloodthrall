---
name: root-cause
description: Finds why something fails before changing it. Use for any bug, failing test, compiler error that comes back, crash or strange result, and always when a first fix did not work.
source: Adapted from Superpowers 7.1.0 by Jesse Vincent
license: MIT
---

# Find the cause, then fix it once

Do not change anything until you can say what causes the failure and why. Changing things to see what happens hides the cause and adds new ones.

## 1. Look

1. Read the whole error, from the first line: the file, the line, the code between brackets. The compiler of Blood often says the answer in `hint` or `fix`. Look up a code you do not know with `blood_docs`, kind `guide`, topic `traps` or `effects`.
2. Make it fail on purpose, with `blood` `test` or `run`. Find the smallest input that does it. If it does not fail every time, say so and look for what changes: the time, the order, a file left behind.
3. Ask what changed since it worked. The conversation and the user know it.
4. Follow the wrong value backwards, with `search` and `read_file`: where it is used, who passed it, where it was born. The place that complains is rarely the place that is wrong.
5. If the value goes through several parts, print it with `dbg(value)` where it enters and where it leaves each one, run once, and see which part breaks it.

## 2. Compare

Find something similar that works, in this project or in the official examples (the `blood` skill has them), and read it whole. List every difference, the ones that look harmless too.

## 3. Try one idea

Say it in one sentence: "I think the cause is this, because of that". Make the smallest change that proves it or discards it. If it was wrong, undo it before trying the next one. Never pile one fix on another.

## 4. Fix

1. Write a test that fails because of this cause, and see it fail with `blood` `test`.
2. Fix the cause, in the one place where it is, and nothing else.
3. Run `check` and every test, not only the new one. Take out every `dbg`.
4. Look with `search` for the same mistake in other places, and say where it is.

**After three fixes that did not work, stop.** The design is probably what is wrong, not the line. Tell the user what you tried, what each attempt showed, and what you would change.

## Answer

In the user's language: what failed, why, what you changed, and the test that watches over it. If you could not find the cause, say so, with what you ruled out. Never present a guess as the cause.
