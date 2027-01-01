#!/bin/sh
# Installs Bloodthrall, or updates it.
#   In a clone of the repository:  ./install.sh   builds the program.
#   Anywhere else:                 curl … | sh    downloads the latest release, already built.
set -eu

repository=https://github.com/MitsuriKan255/bloodthrall
blood="$HOME/.blood/bin/blood"
bin="$HOME/.local/bin"
app="$HOME/.local/share/bloodthrall"

fail() { echo "bloodthrall: $1" >&2; exit 1; }

# Asks on the terminal even when this script arrives through a pipe. Without one, the answer is no.
agree() {
  { : </dev/tty; } 2>/dev/null || return 1
  printf '%s [Y/n] ' "$1" >/dev/tty
  read -r answer </dev/tty || return 1
  case "$answer" in ''|[Yy]|[Yy]es) return 0 ;; *) return 1 ;; esac
}

need_blood() {
  if [ -x "$blood" ]; then
    # `default` is a link to `toolchains/v0.0.30`.
    have=$(basename "$(readlink "$HOME/.blood/default" 2>/dev/null)" | sed 's/^v//')
    case "$have" in ''|*[!0-9.]*) return ;; esac
    [ "$(printf '0.0.30\n%s\n' "$have" | sort -V | head -1)" != 0.0.30 ] || return 0
    echo "Bloodthrall needs Blood 0.0.30 or later, and $have is installed. Update it with:"
    echo "  ~/.blood/bin/blood update"
    missing=1
    return
  fi
  echo "Bloodthrall needs Blood 0.0.30, which is not installed."
  if agree "Download and run the official installer from https://blood-lang.org?"; then
    curl --proto '=https' -fsSL https://blood-lang.org/install.sh | sh -s -- --version 0.0.30
    [ -x "$blood" ] || fail "Blood could not be installed."
  else
    echo "Install it with:"
    echo "  curl -fsSL https://blood-lang.org/install.sh | sh -s -- --version 0.0.30"
    missing=1
  fi
}

has_clang() { xcode-select -p >/dev/null 2>&1 && xcrun --find clang >/dev/null 2>&1; }

# Before anything else, so that nothing is left half installed.
can_link() {
  if [ -e "$bin/bloodthrall" ] && [ ! -L "$bin/bloodthrall" ]; then
    fail "$bin/bloodthrall already exists and is not a symbolic link. It was not modified."
  fi
}

link() {
  mkdir -p "$bin"
  ln -sfn "$1/bin/bloodthrall" "$bin/bloodthrall"
}

build() {
  cd "$1"
  can_link
  need_blood
  [ -z "$missing" ] || exit 1
  has_clang || fail "the Xcode Command Line Tools are missing. Run: xcode-select --install"
  echo "Building Bloodthrall…"
  "$blood" build --release
  link "$(pwd -P)"
}

download() {
  # Tests replace this address with a server on the same Mac.
  from="${BLOODTHRALL_RELEASE:-$repository/releases/latest/download}"
  file=bloodthrall-macos-arm64.tar.gz
  can_link
  [ ! -e "$app/.git" ] || fail "$app is a clone of the repository. Run ./install.sh there instead."
  if [ -e "$app" ] && [ ! -x "$app/bin/bloodthrall" ]; then
    fail "$app exists and is not a Bloodthrall installation. It was not modified."
  fi
  mkdir -p "$(dirname "$app")"
  # Next to its final place, so that the last step is a rename and never half an installation.
  temporary=$(mktemp -d "$app.XXXXXX")
  # If it stops halfway, the previous version goes back to its place.
  trap 'if [ -e "$temporary/old" ] && [ ! -e "$app" ]; then mv "$temporary/old" "$app"; fi; rm -rf "$temporary"' EXIT
  trap 'exit 1' HUP INT TERM
  echo "Downloading Bloodthrall…"
  for name in "$file" SHA256SUMS.txt; do
    curl -fsSL -o "$temporary/$name" "$from/$name" || fail "$from/$name could not be downloaded."
  done
  (cd "$temporary" && grep " $file\$" SHA256SUMS.txt | shasum -a 256 -c - >/dev/null 2>&1) \
    || fail "the download is damaged: its checksum does not match. Nothing was installed."
  tar -xzf "$temporary/$file" -C "$temporary"
  [ -x "$temporary/bloodthrall/bin/bloodthrall" ] || fail "the download is not complete. Nothing was installed."
  "$temporary/bloodthrall/bloodthrall" --version >/dev/null 2>&1 || fail "the program does not run on this Mac. Nothing was installed."
  if [ -e "$app" ]; then mv "$app" "$temporary/old"; fi
  mv "$temporary/bloodthrall" "$app"
  link "$app"
  need_blood
  if ! has_clang; then
    echo "Blood also needs the Xcode Command Line Tools to build programs. Install them with:"
    echo "  xcode-select --install"
  fi
}

# Everything is in functions, so that a download cut in the middle does nothing.
main() {
  missing=
  [ "$(uname -sm)" = "Darwin arm64" ] || fail "a Mac with Apple Silicon is required."
  here=$(dirname "$0")
  if [ -f "$0" ] && [ -f "$here/package.blood" ] && [ -f "$here/src/main.blood" ]; then build "$here"; else download; fi
  echo "Installation complete. Run: bloodthrall"
  case ":$PATH:" in
    *":$bin:"*) ;;
    *) printf 'Add %s to your PATH first:\n  echo '\''export PATH="$HOME/.local/bin:$PATH"'\'' >> ~/.zshrc && exec zsh\n' "$bin" ;;
  esac
}

main
