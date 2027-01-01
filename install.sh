#!/bin/sh
# Builds Bloody Code and adds the `bloody-code` command. Run it again after `git pull` to update.
set -eu
cd "$(dirname "$0")"
here=$(pwd -P)
blood="$HOME/.blood/bin/blood"
bin="$HOME/.local/bin"

[ "$(uname -sm)" = "Darwin arm64" ] || { echo "Bloody Code requires a Mac with Apple Silicon." >&2; exit 1; }
if [ ! -x "$blood" ]; then
  echo "Bloody Code requires Blood 0.0.30. Install it with:" >&2
  echo "  curl -fsSL https://blood-lang.org/install.sh | sh -s -- --version 0.0.30" >&2
  exit 1
fi
xcrun --find clang >/dev/null 2>&1 || { echo "The Xcode Command Line Tools are missing. Run: xcode-select --install" >&2; exit 1; }

echo "Building Bloody Code…"
"$blood" build --release

mkdir -p "$bin"
if [ -e "$bin/bloody-code" ] && [ ! -L "$bin/bloody-code" ]; then
  echo "$bin/bloody-code already exists and is not a symbolic link. It was not modified." >&2
  exit 1
fi
ln -sfn "$here/bin/bloody-code" "$bin/bloody-code"

echo "Installation complete. Run: bloody-code"
case ":$PATH:" in
  *":$bin:"*) ;;
  *) printf 'Add %s to your PATH first:\n  echo '\''export PATH="$HOME/.local/bin:$PATH"'\'' >> ~/.zshrc && exec zsh\n' "$bin" ;;
esac
