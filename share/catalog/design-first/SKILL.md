---
name: design-first
description: Agrees on what to build before writing any code. Use when the user asks for a new program, a new feature or a change of behaviour and something that matters is not decided yet.
source: Adapted from Superpowers 7.1.0 by Jesse Vincent
license: MIT
---

# Design before code

What the user wants is usually clearer in your head than in their request. Find out what it is, and why, before anything is built.

## First, decide how much is missing

- **Everything that matters is in the request.** Do it, and say what you did. This skill is over.
- **A small program of its own, and what was left out has an obvious answer.** Build it, and say which answers you chose so that the user can change them.
- **Something that would change what gets built is missing.** Follow the steps below, and write nothing until the user agrees.

## Steps

1. Look before you ask. Read the project with `list_files`, `search` and `read_file` until you can explain how the parts involved work today. Never ask what the files or the conversation already answer.
2. Say in a few lines what you understood: what it is, who uses it and what for. Add what you found that changes things: a limit, a conflict, a cheaper way.
3. Ask one question at a time, only if its answer changes what gets built. When you can name the options, give them, say what each one costs and which you would pick.
4. Check with `blood_docs` that Blood can do it, before promising it. If it needs a package, name it here.
5. Show two or three ways to build it, with your choice and the reason. If only one makes sense, say so.
6. Write the design in the chat, in the size that the work deserves:
   - what it does, as the user sees it: the screens, the commands, the files;
   - what it does not do;
   - how it is divided: the files and what each one is responsible for;
   - what happens when something goes wrong;
   - how it will be tested.
7. Ask whether that is it. Agreement covers only what you showed: if the work grows, stop and say so.

Once the user agrees, offer to save the design in the project as `docs/design.md`. For work with several parts, go on with the `write-plan` skill if it is on.

## Keep in mind

- Leave out every feature that nobody asked for. Mention it in one line if it matters.
- Something with a look deserves a drawing: a few lines of text in the shape of the screen.
- If the user says "just build it", build it: state your decisions in a line each and start.
