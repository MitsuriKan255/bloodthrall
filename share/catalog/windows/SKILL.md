---
name: windows
description: Builds programs with windows, buttons, fields and lists with Blood's own `ui` package. Use for a desktop app, a graphical tool or anything that opens a window.
source: Made for Bloodthrall
license: MIT
---

# Programs with windows

`ui` draws the window and `ui.app` opens it. Start from the example of this skill, which compiles with Blood 0.0.30: open `example/main.blood` and `example/package.blood` with the `file` argument of `skill`.

## Start

1. `new_project`, and then `add_package` for `ui` and for `ui.app`. The first one uses native code and asks to approve a callback: tell the user before, so that the question is no surprise.
2. Write the state, the messages and `on` first, with their tests. Then `draw`.
3. Look up what you need with `blood_docs`: kind `guide`, topic `ui`; kind `find`, pattern `ui.View.*` or `ui.kit.*`; kind `show` for one name.

## How it is made

- **State:** a struct with everything the window shows. **Messages:** an enum with everything that can happen.
- **`draw(s, mut v)`** declares the whole window from the state, each time. It changes nothing and opens no files.
- **`on(mut s, move msg)`** is the only place that changes the state, so it is tested without a window.

```blood
pub fn main() -> u8 {
    provide { ui.WindowHost } {
        ui.app.run("Tasks", 460.0, 560.0, State {}, { s, mut v => draw(s, mut v) }, { mut s, move msg, mut _c => on(mut s, move msg) })
    }
}
```

## What usually goes wrong

- Each container and each control needs a key that is different from its neighbours and always the same for the same thing: `"t$i"` in a list.
- `ui.Box` is for size and space, `ui.Style` for colors, letters and corners. `h: .Fill` makes something take the height that is left; without it, a `v.scroll` has nothing to scroll in.
- Call `v.style(…)` once before a loop, not inside it.
- Long text does not shorten itself: give it room, or cut it.
- A list of thousands of lines must not be declared whole: look up `ui.View` lists in the guide.
- Work that takes long stops the window. Do it in a program or a task of its own, and say that it is under way.

## Look

Two or three colors, one size for text and one for titles, and the same space everywhere. Light text on a dark ground needs real contrast. Every control says what it does, the keyboard can do what the mouse does, and an empty list explains what to do first.

## Checking it

You have no screen: `blood` `run` would open a window that nobody closes. Test `on` and everything that calculates, run `check`, and tell the user to open it with the Run button or with `/run`, and what to look at. Never say that it looks right: you have not seen it.
