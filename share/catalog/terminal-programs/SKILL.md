---
name: terminal-programs
description: Builds interactive programs for the terminal with menus, lists and keys, with Blood's own `tui` package. Use for a text interface, a game in the terminal or a menu that is walked with the arrows.
source: Made for Bloodthrall
license: MIT
---

# Programs for the terminal

For a command that reads something, prints and ends, this is not needed: `std.os.args()` and `std.sys.Stdio` are enough. `tui` is for the ones that take the whole screen and answer to keys.

Start from the example of this skill, which compiles with Blood 0.0.30: open `example/main.blood` and `example/package.blood` with the `file` argument of `skill`.

## Start

1. `new_project`, and then `add_package` for `tui`, `terminal` and `ui.tokens`.
2. Add `ffi: Ffi {}` to `package.blood`, because `main` talks to the terminal.
3. Write the state and the function for the keys first, with their tests. Then `draw`.
4. Look up the rest with `blood_docs`: kind `guide`, topic `ui`; kind `find`, pattern `tui.View.*`.

## How it is made

- **`draw(s, mut v)`** declares the whole screen from the state. It changes nothing.
- **`on_key(mut s, ev)`** changes the state and answers `.Redraw`, `.None` or `.Quit`.
- **`main`** opens the terminal and hands both to `tui.run`. Copy it from the example: it closes the terminal well, also after Ctrl+C.

```blood
    if tui.matches_chord(tui.chord(terminal.KEY_DOWN, 0), ev) { s.at = (s.at + 1) % n; return .Redraw }
```

## What usually goes wrong

- Text that the program did not write (names of files, replies, pasted text) goes through `v.text_untrusted`, or it could give orders to the terminal.
- Measure text with `std.text.str_width`, not with its length: many letters take two columns or none.
- The window can be tiny. Nothing may fail with 20 columns and 5 rows.
- Ctrl+C has to leave. Say on screen which key leaves and which ones do something.
- Check that there is a terminal before opening it, and say it in plain words if there is none.

## Checking it

You have no terminal, so `blood` `run` cannot show it. `tui.TestApp` draws in memory: test the keys and what the screen says, in a small size too. Then tell the user to start it with `/run`, or in their terminal with `bloodthrall run` and the name of the project.
