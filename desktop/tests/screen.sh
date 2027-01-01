#!/bin/sh
# Runs a command on a screen in memory with a window manager and a session bus. Inside the container.
set -eu
export DISPLAY=:7 XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-$(mktemp -d)}"
# The tests take the screenshots from there.
SCREEN=$(mktemp -d)
export SCREEN
Xvfb "$DISPLAY" -screen 0 1400x900x24 -fbdir "$SCREEN" >/dev/null 2>&1 &
screen=$!
trap 'kill $screen 2>/dev/null || :' EXIT
for _ in $(seq 50); do [ ! -S /tmp/.X11-unix/X7 ] || break; sleep 0.1; done
openbox >/dev/null 2>&1 &
dbus-run-session -- "$@"
