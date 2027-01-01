---
name: performance
description: Makes a slow Blood program faster by measuring before and after each change. Use for "it is slow", "it takes too long", "it uses too much memory" or a program that has to handle a lot of data.
source: Made for Bloodthrall
license: MIT
---

# Faster, with numbers

Never say that something is faster without two numbers: before and after, same data, same computer. Most of the time goes to one or two places, and they are rarely the ones you would bet on.

The example of this skill, which compiles with Blood 0.0.30, measures two ways of doing the same: open `example/main.blood` with the `file` argument of `skill`.

## Steps

1. Ask what is slow, with how much data, and what would be enough. Without a goal there is no end.
2. Make sure the tests pass and cover what you will touch. A fast wrong answer is worth nothing.
3. Measure. Write a small `main` that makes the same data every time, runs the work several times and prints the best with `std.perf.now_ns()`. Keep the result alive with `black_box()`. `std.perf.heap_allocs()` counts the pieces of memory that were asked for.
4. Divide: measure the parts and follow the biggest one. Say the numbers.
5. Change one thing. Measure again. If it is not clearly better, put it back: it only makes the code harder.
6. Stop when it is enough, run every test, and take out what you wrote to measure.

`blood` `run` builds for development. The numbers compare one version with another, not with how the finished program will go: for that, the user can start it with `blood run --release`.

## Where to look, in this order

- **Work that grows with the square of the data:** searching a list for every element, `Vec.remove(0)` in a loop, adding to the beginning. A `Map` or a `Set`, sorting once or `std.VecDeque` change everything.
- **Doing the same twice:** reading a file again, calculating inside a loop what does not change in it.
- **Copies:** `.clone()` in a loop, `Vec.get`, which copies what it finds. Borrow with `v[i]` or `get_view`, and move what is not needed any more.
- **Memory asked for again and again:** keep the buffer and use `clear()`, or ask for it once with `Vec.with_capacity`.
- **Many small reads or writes:** gather them in `std.bytes.Bytes` and write once.
- **Only then**, several tasks at once with `std.tasks`. Look up the guide topic `perf` with `blood_docs` first.

## Answer

What was slow and why, the numbers before and after, what you changed, and what it costs: more memory, more code or nothing.
