---
name: web-servers
description: Builds web servers and JSON APIs with Blood's own `http` package, tested without opening a port. Use for an API, a web server, a webhook or a program that others call over HTTP.
source: Made for Bloodthrall
license: MIT
---

# Web servers and APIs

Start from the example of this skill, which compiles with Blood 0.0.30: open `example/main.blood` and `example/package.blood` with the `file` argument of `skill`.

## Start

1. `new_project`, and then `add_package` for `http`. It needs the three `Grant`s that the example has: put them in `package.blood` first.
2. Write the API as a `service` with `@derive(http.Api)`: each function is a path. A `layer` answers the calls.
3. Look up the rest with `blood_docs`: kind `guide`, topic `http`; kind `find`, pattern `http.Response.*`.

## How it is made

- **The service** says which paths there are, what they receive and what they answer.
- **The layer** does the work and keeps the data. Another layer with the same service can keep it in a file, and the paths do not change.
- **Errors** are types in `fails`. Each one has its status: `std.NotFound` is a 404, and yours say theirs with `impl http.Status`.

```blood
impl http.Status for Refused {
    fn status(e: Refused) -> u16 { match e { .Empty => 422, .TooLong => 413 } }
}
```

## Safety

- Everything that arrives was written by a stranger. Check its length, its type and its range before keeping it, and answer with an error that says what is wrong and nothing about the inside.
- `http.serve` only listens on this computer. Opening it to others is the user's decision: ask, and say that it then needs TLS and somebody who checks who calls.
- Keys and passwords come from the environment when the program runs, never from the code, and are never written in the log or in an answer.
- A failure that is not a type, such as an index out of range, ends the whole server. Use `checked_add`, `get_view` and `??` with anything that came from a request.

## Checking it

`http.call` hands a request to the app without a port, so `blood` `test` covers every path: the good answer, what does not exist and what is refused. A server never ends by itself, and `blood` `run` stops it after a minute: do not use it to check. Tell the user to start it with the Run button or with `/run`, and the address to open.
