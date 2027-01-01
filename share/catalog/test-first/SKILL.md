---
name: test-first
description: Writes the test before the code, and sees it fail. Use for a new behaviour or a bug fix in a project where being right matters more than being quick.
source: Adapted from Superpowers 7.1.0 by Jesse Vincent
license: MIT
---

# The test goes first

If you never saw a test fail, you do not know whether it tests anything.

## The round

1. **Write one test** for one behaviour, in a file that ends in `_tests.blood`. Its name says what happens: `test "an empty name is refused"`. Use real values, and call the function the way you wish it worked.
2. **See it fail** with `blood` `test`. A name that does not exist yet is a good reason. A mistake in the test is not: fix it and run it again. If it passes at once, it tests something that was already there: change it.
3. **Write the least code** that makes it pass. Nothing for later.
4. **See it pass**, with all the others. If another one broke, fix that now. Fix the code, not the test.
5. **Tidy up** with everything passing: names, repetition. No new behaviour here.

Then the next behaviour. Bloodthrall runs the tests again when you finish, so a test left failing comes back to you.

## A good test

- It checks what the program does, not how: the result, the file that was written, the error that came out.
- It covers the edges that people reach: nothing, one, too many, text that is not a number, a file that does not exist.
- It needs no network, no clock and no real data. In Blood, what a function reaches is in its `needs`, and a test gives it something else with `provide`: `std.r#test.TempDir` for files, a layer of its own for the rest.
- It is small. An "and" in its name usually means two tests.

Separate what decides from what touches the screen or the disk: a function that receives a state and gives back another is tested in one line.

## When it does not fit

A quick experiment, a file of settings or the look of a window do not need this. Say that you skip it, and why. If code was written before its test, do not pretend: write the test now, break the code on purpose to see the test fail, and put it back.
