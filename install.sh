#!/bin/sh
# Installs Bloodthrall, or updates it.
#   In a clone of the repository:  ./install.sh   builds the program.
#   Anywhere else:                 curl … | sh    downloads the latest release, already built.
#   With --desktop:                curl … | sh -s -- --desktop    downloads Bloodthrall Desktop, for macOS.
set -eu

repository=https://github.com/MitsuriKan255/bloodthrall
blood="$HOME/.blood/bin/blood"
bin="$HOME/.local/bin"
app="$HOME/.local/share/bloodthrall"

fail() { echo "bloodthrall: $1" >&2; exit 1; }

# Asks on the terminal even when this script arrives through a pipe. Without one, the answer is no.
agree() {
  # In a shell of its own, because some end when this fails.
  (: </dev/tty) 2>/dev/null || return 1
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

# What Blood and the sandbox use from the system. Leaves in `lacks` what there is to do.
check_system() {
  lacks=
  if [ "$system" = Darwin ]; then
    { xcode-select -p && xcrun --find clang; } >/dev/null 2>&1 \
      || lacks="Blood needs the Xcode Command Line Tools to build programs. Install them with:
  xcode-select --install"
    return
  fi
  packages=
  # Blood accepts clang 16 or later, and 18 or later on ARM.
  oldest=16
  [ "$processor" = x86_64 ] || oldest=18
  have=$(clang -dumpversion 2>/dev/null | sed 's/[^0-9].*//')
  [ "${have:-0}" -ge "$oldest" ] || packages=" clang"
  command -v git >/dev/null 2>&1 || packages="$packages git"
  [ -x /usr/bin/bwrap ] || packages="$packages bubblewrap"
  if [ -n "$packages" ]; then
    lacks="Some packages of your system are missing (clang has to be version $oldest or later):"
    if command -v apt-get >/dev/null 2>&1; then lacks="$lacks
  sudo apt install$packages"
    elif command -v dnf >/dev/null 2>&1; then lacks="$lacks
  sudo dnf install$packages"
    elif command -v pacman >/dev/null 2>&1; then lacks="$lacks
  sudo pacman -S$packages"
    else lacks="$lacks$packages"; fi
  elif ! /usr/bin/bwrap --unshare-user --unshare-pid --ro-bind / / --proc /proc --dev /dev true 2>/dev/null; then
    lacks="This system does not let bubblewrap create a sandbox, and Bloodthrall does not run without one.
See $repository#sandbox-on-linux"
  fi
}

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
  check_system
  # A sandbox that does not work does not stop the build: the next step says what to do.
  case "$lacks" in *--install|*packages*) fail "$lacks" ;; esac
  echo "Building Bloodthrall…"
  "$blood" build --release
  link "$(pwd -P)"
}

# Leaves a file of the latest release in `temporary`, if its checksum is right.
fetch() {
  # Tests replace this address with a server on the same computer.
  from="${BLOODTHRALL_RELEASE:-$repository/releases/latest/download}"
  for name in "$1" SHA256SUMS.txt; do
    curl -fsSL -o "$temporary/$name" "$from/$name" || fail "$from/$name could not be downloaded."
  done
  (cd "$temporary" && grep " $1\$" SHA256SUMS.txt | $sums -c - >/dev/null 2>&1) \
    || fail "the download is damaged: its checksum does not match. Nothing was installed."
}

ours() { [ "$(/usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$1/Contents/Info.plist" 2>/dev/null)" = dev.pages.bloodthrall.desktop ]; }

desktop() {
  [ "$system" = Darwin ] || fail "Bloodthrall Desktop is only available for macOS. Without --desktop, this script installs the CLI."
  # Tests replace this folder.
  folder="${BLOODTHRALL_APPLICATIONS:-/Applications}"
  [ -w "$folder" ] || folder="$HOME/Applications"
  place="$folder/Bloodthrall.app"
  if [ -e "$place" ] && ! ours "$place"; then fail "$place exists and is not Bloodthrall Desktop. It was not modified."; fi
  mkdir -p "$folder"
  temporary=$(mktemp -d "$folder/.bloodthrall.XXXXXX")
  trap '/usr/bin/hdiutil detach -quiet -force "$temporary/disk" 2>/dev/null || :; if [ -e "$temporary/old" ] && [ ! -e "$place" ]; then mv "$temporary/old" "$place"; fi; rm -rf "$temporary"' EXIT
  trap 'exit 1' HUP INT TERM
  echo "Downloading Bloodthrall Desktop…"
  file=bloodthrall-desktop-macos-arm64.dmg
  fetch "$file"
  mkdir "$temporary/disk"
  /usr/bin/hdiutil attach -quiet -nobrowse -readonly -mountpoint "$temporary/disk" "$temporary/$file" \
    || fail "the download could not be opened. Nothing was installed."
  /usr/bin/ditto "$temporary/disk/Bloodthrall.app" "$temporary/new" && ours "$temporary/new" && /usr/bin/codesign --verify --deep --strict "$temporary/new" 2>/dev/null \
    || fail "the download is not complete. Nothing was installed."
  if [ -e "$place" ]; then mv "$place" "$temporary/old"; fi
  mv "$temporary/new" "$place"
  need_blood
  check_system
  echo "Bloodthrall Desktop is in $place. Open it from there, or run: open \"$place\""
  [ -z "$lacks" ] || printf '\nBefore that:\n%s\n\n' "$lacks"
}

download() {
  case "$system $processor" in
    Darwin*) file=bloodthrall-macos-arm64.tar.gz ;;
    *x86_64) file=bloodthrall-linux-x86_64.tar.gz ;;
    *) file=bloodthrall-linux-arm64.tar.gz ;;
  esac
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
  echo "Downloading Bloodthrall CLI…"
  fetch "$file"
  tar -xzf "$temporary/$file" -C "$temporary"
  [ -x "$temporary/bloodthrall/bin/bloodthrall" ] || fail "the download is not complete. Nothing was installed."
  if ! "$temporary/bloodthrall/bloodthrall" --version >/dev/null 2>&1; then
    [ "$system" = Darwin ] || fail "the program does not run on this system: it needs glibc 2.38 or later. Nothing was installed."
    fail "the program does not run on this Mac. Nothing was installed."
  fi
  if [ -e "$app" ]; then mv "$app" "$temporary/old"; fi
  mv "$temporary/bloodthrall" "$app"
  link "$app"
  need_blood
  check_system
}

# Everything is in functions, so that a download cut in the middle does nothing.
main() {
  missing=
  lacks=
  system=$(uname -s) processor=$(uname -m)
  sums="shasum -a 256" profile=.zshrc
  case "$system $processor" in
    "Darwin arm64") ;;
    "Linux x86_64"|"Linux aarch64")
      sums=sha256sum
      case "${SHELL:-}" in */zsh) ;; *) profile=.bashrc ;; esac ;;
    *) fail "a Mac with Apple Silicon, or Linux on x86_64 or ARM64, is required." ;;
  esac
  case "${1:-}" in
    "") ;;
    --desktop) desktop; return ;;
    *) fail "unknown option: $1. The only one is --desktop." ;;
  esac
  here=$(dirname "$0")
  if [ -f "$0" ] && [ -f "$here/package.blood" ] && [ -f "$here/src/main.blood" ]; then build "$here"; else download; fi
  echo "Installation complete. Run: bloodthrall"
  [ -z "$lacks" ] || printf '\nBefore that:\n%s\n\n' "$lacks"
  case ":$PATH:" in
    *":$bin:"*) ;;
    *) printf 'Add %s to your PATH first:\n  echo '\''export PATH="$HOME/.local/bin:$PATH"'\'' >> ~/%s && exec "$SHELL"\n' "$bin" "$profile" ;;
  esac
}

main "$@"
