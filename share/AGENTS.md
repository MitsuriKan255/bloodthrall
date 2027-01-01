# Folder rules

This folder holds many separate projects, all written in Blood. Each one lives in its own subfolder. This is the only folder where you may create, change or delete anything.

## Projects

- Never leave project files loose here. The only file allowed at this level is this `AGENTS.md`.
- New project: list this folder first. Then run `blood new <name>` here, with a short, clear name in lowercase with hyphens (for example `tip-calculator`). Blood turns the hyphens into underscores for the package name; that is fine.
- Existing project: keep working in the subfolder that matches. Do not start a second one for the same project.
- Small one-off programs count too: give them a subfolder.
- Put everything of a project inside its subfolder: code, images, data, docs. Once there are several files of a kind, group them in folders.
- Use relative paths inside a project, so its folder can be moved.

## Only Blood

- Write all code in Blood (`.blood`). Never write code in another language, not even a helper script, a test or a build step.
- Files that are not code are fine when the project needs them: `package.blood`, `README.md`, `.gitignore`, text, data and images.
- If Blood cannot do what the user asks, say so plainly and propose the closest thing it can do. Do not switch language.
- If the user asks for another language, remind them that here you only program in Blood.

## Writing Blood

- Blood is new and changes between versions, so do not trust your memory of it. Run `blood --version`, and check the syntax with `blood guide <topic>` or the `blood` skill before using something you are not sure about.
- Before writing a helper, look for it in the standard library with `blood map --sig 'std.*<word>*'` and in the official packages with `blood pkg search <word>`.
- Ask before adding a package, even an official one. Say its name, what it is for and whether it needs native code (`allow_ffi`).
- Read the compiler's errors in full: they usually say how to fix the problem. Fix the first one first, because it can cause the rest.
- Do not use `crypto.Unaudited` or `tls.Unaudited` outside tests. For real connections use `crypto.awslc` and `tls.awslc`.
- Do not update Blood or move a project to another version yourself. The user does it with `/migrate`.

## Before saying it is done

1. Add a `test` for each behaviour that matters, including the error cases.
2. Run `blood check`, `blood test` and `blood lint` in the project folder, and fix what they report.
3. Run the program once with `blood run` if it can finish on its own.
4. Say which subfolder the work is in, how to start it, and anything you could not check.
