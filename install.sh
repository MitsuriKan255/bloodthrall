#!/bin/sh
# Installs Bloodthrall, or updates it.
#   In a clone of the repository:  ./install.sh   builds the program.
#   Anywhere else:                 curl … | sh    downloads the latest release, already built.
#   With --desktop:                curl … | sh -s -- --desktop    downloads Bloodthrall Desktop.
# A copy of it goes inside the program, and `bloodthrall update` uses it: see "Updates" below.
set -eu

repository=https://github.com/MitsuriKan255/bloodthrall
blood="$HOME/.blood/bin/blood"
bin="$HOME/.local/bin"
app="$HOME/.local/share/bloodthrall"
# The oldest Blood that Bloodthrall works with.
needs=0.0.30
# The public half of the key that signs the releases, in one line: its file without the first and the
# last one. `scripts/release.sh` says how to make the pair. While this is empty, a first
# installation only checks the checksums, and nothing can be updated from inside the program.
release_key=MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAE4uf/fBQ3ZHLPisAohvRt56wdS1TAOrdEPxgSUMWtcfoTokBJfknuF9e4UKRxYxhVXYhRiiWZA9yUqeoHWw/bWQ==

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
    [ "$(printf '%s\n%s\n' $needs "$have" | sort -V | head -1)" != $needs ] || return 0
    echo "Bloodthrall needs Blood $needs or later, and $have is installed. Update it with:"
    echo "  ~/.blood/bin/blood update"
    missing=1
    return
  fi
  echo "Bloodthrall needs Blood $needs, which is not installed."
  if agree "Download and run the official installer from https://blood-lang.org?"; then
    curl --proto '=https' -fsSL https://blood-lang.org/install.sh | sh -s -- --version $needs
    [ -x "$blood" ] || fail "Blood could not be installed."
  else
    echo "Install it with:"
    echo "  curl -fsSL https://blood-lang.org/install.sh | sh -s -- --version $needs"
    missing=1
  fi
}

# What the window uses on Linux, added to `packages`. The names are those of Debian, Fedora or Arch.
check_desktop() {
  if command -v dnf >/dev/null 2>&1; then
    secret=libsecret notify=libnotify driver=mesa-vulkan-drivers
    libraries="libwayland-client libxkbcommon libxcb freetype harfbuzz fontconfig vulkan-loader"
  elif command -v pacman >/dev/null 2>&1; then
    secret=libsecret notify=libnotify driver=vulkan-swrast
    libraries="wayland libxkbcommon libxcb freetype2 harfbuzz fontconfig vulkan-icd-loader"
  else
    secret=libsecret-tools notify=libnotify-bin driver=mesa-vulkan-drivers
    libraries="libwayland-client0 libxkbcommon0 libxcb1 libxcb-randr0 libfreetype6 libharfbuzz0b libfontconfig1 libvulkan1"
  fi
  # The library of Vulkan is opened by the window itself, so `ldd` does not name it.
  if ldd "$1/bin/Bloodthrall" 2>&1 | grep -q 'not found' || ! PATH="$PATH:/sbin:/usr/sbin" ldconfig -p 2>/dev/null | grep -q 'libvulkan\.so\.1'; then
    packages="$packages $libraries"
  fi
  ls /usr/share/vulkan/icd.d/*.json /etc/vulkan/icd.d/*.json 2>/dev/null | grep -q . || packages="$packages $driver"
  [ -x /usr/bin/secret-tool ] || packages="$packages $secret"
  command -v zenity >/dev/null 2>&1 || command -v kdialog >/dev/null 2>&1 || packages="$packages zenity"
  command -v notify-send >/dev/null 2>&1 || packages="$packages $notify"
  command -v xdg-open >/dev/null 2>&1 || packages="$packages xdg-utils"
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
  [ -z "$window" ] || check_desktop "$window"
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
  if [ -e "$bin/$1" ] && [ ! -L "$bin/$1" ]; then
    fail "$bin/$1 already exists and is not a symbolic link. It was not modified."
  fi
}

# link FOLDER COMMAND
link() {
  mkdir -p "$bin"
  ln -sfn "$1/bin/$2" "$bin/$2"
}

build() {
  cd "$1"
  can_link bloodthrall
  need_blood
  [ -z "$missing" ] || exit 1
  check_system
  # A sandbox that does not work does not stop the build: the next step says what to do.
  case "$lacks" in *--install|*packages*) fail "$lacks" ;; esac
  echo "Building Bloodthrall…"
  "$blood" build --release
  link "$(pwd -P)" bloodthrall
}

# What is left behind when this ends, however it ends: the previous version, if it was taken out of
# its place and the new one did not get there.
clean() {
  [ -z "$loading" ] || kill "$loading" 2>/dev/null || :
  [ -n "$temporary" ] || return 0
  if [ -d "$temporary/disk" ]; then /usr/bin/hdiutil detach -quiet -force "$temporary/disk" 2>/dev/null || :; fi
  if [ -e "$temporary/old" ] && [ ! -e "$place" ]; then mv "$temporary/old" "$place"; fi
  rm -rf "$temporary"
}

# Next to the final place, so that the last step is a rename and never half an installation.
make_temporary() {
  trap clean EXIT
  trap 'exit 1' HUP INT TERM
  temporary=$(mktemp -d "$(dirname "$place")/.bloodthrall-download.XXXXXX")
}

# load NAME LIMIT: leaves a file of the release in `temporary`. It is the latest release, or the one
# of `wanted`. With `lines`, it says how much has arrived.
load() {
  from="$repository/releases/latest/download"
  [ -z "$wanted" ] || from="$repository/releases/download/v$wanted"
  # Tests replace this address with a server on the same computer.
  from="${BLOODTHRALL_RELEASE:-$from}"
  curl --proto-redir =https --connect-timeout 20 --speed-limit 1 --speed-time 60 --max-filesize "$2" -fsSL -o "$temporary/$1" "$from/$1" &
  loading=$!
  while [ -n "$lines" ] && kill -0 "$loading" 2>/dev/null; do
    have=$(wc -c < "$temporary/$1" 2>/dev/null) || have=0
    echo "progress $((have * 100 / $2))"
    sleep 0.3
  done
  wait "$loading" || { loading=; fail "$1 could not be downloaded from $from. Nothing was installed."; }
  loading=
}

# Leaves the list of files of the release in `temporary`, if the author signed it. Besides the
# checksums, it says which version they are of, so that an old one cannot pass for a new one.
load_list() {
  load SHA256SUMS.txt 65536
  [ -n "$release_key" ] || return 0
  [ -x /usr/bin/openssl ] || fail "openssl is missing, and without it the signature of the release cannot be checked. Install the openssl package of your system. Nothing was installed."
  load SHA256SUMS.txt.sig 1024
  { echo "-----BEGIN PUBLIC KEY-----"; echo "$release_key" | fold -w 64; echo "-----END PUBLIC KEY-----"; } > "$temporary/key"
  /usr/bin/openssl dgst -sha256 -verify "$temporary/key" -signature "$temporary/SHA256SUMS.txt.sig" "$temporary/SHA256SUMS.txt" >/dev/null 2>&1 \
    || fail "the release is not signed by the author of Bloodthrall, or it was changed afterwards. Nothing was installed."
}

# listed WORD: what the list says of itself, in lines like `# Bloodthrall 0.6.0`.
listed() { sed -n "s/^# $1 \([0-9.]*\)\$/\1/p" "$temporary/SHA256SUMS.txt" | head -1; }

# Leaves a file of the release in `temporary`, if its checksum is right.
fetch() {
  load_list
  size=$(listed "Size $1")
  load "$1" "${size:-1000000000}"
  check_sum "$1"
}
check_sum() {
  (cd "$temporary" && grep "^[0-9a-f]\{64\}  $1\$" SHA256SUMS.txt | $sums -c - >/dev/null 2>&1) \
    || fail "the download is damaged: its checksum does not match. Nothing was installed."
}

ours() { [ "$(/usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$1/Contents/Info.plist" 2>/dev/null)" = dev.pages.bloodthrall.desktop ]; }

# Leaves the app of macOS in `$temporary/new`.
load_app() {
  file=bloodthrall-desktop-macos-arm64.dmg
  fetch "$file"
  mkdir "$temporary/disk"
  /usr/bin/hdiutil attach -quiet -nobrowse -readonly -mountpoint "$temporary/disk" "$temporary/$file" \
    || fail "the download could not be opened. Nothing was installed."
  /usr/bin/ditto "$temporary/disk/Bloodthrall.app" "$temporary/new" && ours "$temporary/new" && /usr/bin/codesign --verify --deep --strict "$temporary/new" 2>/dev/null \
    || fail "the download is not complete. Nothing was installed."
  program="$temporary/new/Contents/Resources/bloodthrall/bloodthrall"
}

# The same with the release for this system whose command has the name `$1`.
load_program() {
  case "$system $processor" in
    Darwin*) file=$1-macos-arm64.tar.gz ;;
    *x86_64) file=$1-linux-x86_64.tar.gz ;;
    *) file=$1-linux-arm64.tar.gz ;;
  esac
  fetch "$file"
  mkdir "$temporary/out"
  tar -xzf "$temporary/$file" -C "$temporary/out"
  [ -x "$temporary/out/$1/bin/$1" ] || fail "the download is not complete. Nothing was installed."
  mv "$temporary/out/$1" "$temporary/new"
  program="$temporary/new/bloodthrall"
  [ "$1" = bloodthrall ] || program="$temporary/new/Resources/bloodthrall/bloodthrall"
  if ! "$program" --version >/dev/null 2>&1; then
    [ "$system" = Darwin ] || fail "the program does not run on this system: it needs glibc 2.38 or later. Nothing was installed."
    fail "the program does not run on this Mac. Nothing was installed."
  fi
}

# From `$temporary/new` to its place.
put() {
  if [ -e "$place" ]; then mv "$place" "$temporary/old" || fail "$place could not be replaced. It was not modified."; fi
  mv "$temporary/new" "$place"
}

desktop() {
  # Tests replace this folder.
  folder="${BLOODTHRALL_APPLICATIONS:-/Applications}"
  [ -w "$folder" ] || folder="$HOME/Applications"
  place="$folder/Bloodthrall.app"
  if [ -e "$place" ] && ! ours "$place"; then fail "$place exists and is not Bloodthrall Desktop. It was not modified."; fi
  mkdir -p "$folder"
  make_temporary
  echo "Downloading Bloodthrall Desktop…"
  load_app
  put
  need_blood
  check_system
  echo "Bloodthrall Desktop is in $place. Open it from there, or run: open \"$place\""
  [ -z "$lacks" ] || printf '\nBefore that:\n%s\n\n' "$lacks"
}

# Bloodthrall Desktop for Linux: all in the home folder, without root.
desktop_linux() {
  place="$HOME/.local/share/bloodthrall-desktop"
  menu="$HOME/.local/share/applications/bloodthrall.desktop"
  # The entry of the menu cannot hold them.
  case "$HOME" in *[\"\`\$\\%]*) fail "the path of your home folder has characters that the menu does not accept. Nothing was installed." ;; esac
  if [ -e "$menu" ] && ! grep -q '^Exec=.*/bin/bloodthrall-desktop"$' "$menu"; then
    fail "$menu exists and is not of Bloodthrall Desktop. It was not modified."
  fi
  window="$place"
  download bloodthrall-desktop
  mkdir -p "$(dirname "$menu")"
  sed "s|@place@|$(printf '%s' "$place" | sed 's/[&|]/\\&/g')|" "$place/bloodthrall.desktop" > "$temporary/entry"
  mv "$temporary/entry" "$menu"
  update-desktop-database "$(dirname "$menu")" >/dev/null 2>&1 || :
}

# download NAME: installs in `place` the release for this system whose command has that name.
download() {
  can_link "$1"
  [ ! -e "$place/.git" ] || fail "$place is a clone of the repository. Run ./install.sh there instead."
  if [ -e "$place" ] && [ ! -x "$place/bin/$1" ]; then
    fail "$place exists and is not a Bloodthrall installation. It was not modified."
  fi
  mkdir -p "$(dirname "$place")"
  make_temporary
  if [ -n "$window" ]; then echo "Downloading Bloodthrall Desktop…"; else echo "Downloading Bloodthrall CLI…"; fi
  load_program "$1"
  put
  link "$place" "$1"
  need_blood
  check_system
}

# Updates. `bin/bloodthrall` runs these, always outside the sandbox, with the copy of this file that
# is inside the program. They change nothing but the program, and only for a later version that the
# author signed.

is_version() { echo "$1" | grep -Eqx '(0|[1-9][0-9]{0,4})(\.(0|[1-9][0-9]{0,4})){2}'; }
# newer A B: whether the version A comes after B.
newer() { [ "$1" != "$2" ] && [ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | tail -1)" = "$1" ]; }
need_key() { [ -n "$release_key" ] || fail "this copy of Bloodthrall has no key to check who made an update, so it does not install any. Download the new version from $repository/releases"; }

# --look FOLDER: what the latest release is, in lines. The folder is for the files it needs.
look() {
  need_key
  place="$1/release"
  make_temporary
  load_list
  latest=$(listed Bloodthrall) blood=$(listed Blood)
  is_version "$latest" && is_version "$blood" || fail "the latest release does not say its version."
  # The ones who write a release may also make mistakes: only plain letters, and not too many.
  load NOTES.txt 65536
  check_sum NOTES.txt
  echo "latest $latest"
  echo "needs $blood"
  LC_ALL=C tr -cd '\n\040-\176' < "$temporary/NOTES.txt" | head -c 4000 | cut -c1-400 | head -60 | sed 's/^/note /'
}

# Where a version waits, already checked, until it can be put in its place.
ready_for() { ready="$(dirname "$1")/.$(basename "$1").update"; }

# --get KIND PLACE INSTALLED WANTED: downloads a version, and leaves it ready. KIND is the name of its command.
get() {
  need_key
  place=$2 wanted=$4
  is_version "$3" && is_version "$4" && newer "$4" "$3" || fail "Bloodthrall $4 is not newer than $3, which is installed. Nothing was installed."
  [ -w "$place" ] && [ -w "$(dirname "$place")" ] || fail "there is no permission to change $place. Nothing was installed."
  ready_for "$place"
  # What a download that was cut at once may have left.
  find "$(dirname "$place")" -maxdepth 1 -name '.bloodthrall-download.??????' -user "$(id -u)" -mmin +120 | while IFS= read -r old; do
    if [ -d "$old/disk" ]; then /usr/bin/hdiutil detach -quiet -force "$old/disk" 2>/dev/null || :; fi
    rm -rf "$old" || :
  done
  make_temporary
  if [ "$system $1" = "Darwin bloodthrall-desktop" ]; then load_app; else load_program "$1"; fi
  [ "$(listed Bloodthrall)" = "$wanted" ] && [ "$("$program" --version)" = "$wanted" ] || fail "the release is not version $wanted. Nothing was installed."
  if [ -d "$temporary/disk" ]; then /usr/bin/hdiutil detach -quiet -force "$temporary/disk"; fi
  mkdir "$temporary/ready"
  mv "$temporary/new" "$temporary/ready/new"
  echo "$wanted" > "$temporary/ready/version"
  rm -rf "$ready"
  mv "$temporary/ready" "$ready"
}

# --put PLACE INSTALLED: puts in its place the version that is ready.
put_ready() {
  ready_for "$1"
  place=$1 wanted=$(cat "$ready/version" 2>/dev/null) || fail "there is no update ready."
  is_version "$wanted" && newer "$wanted" "$2" || fail "the version that is ready is not newer than $2, which is installed."
  trap clean EXIT
  trap 'exit 1' HUP INT TERM
  temporary=$ready
  put
}

# Everything is in functions, so that a download cut in the middle does nothing.
main() {
  missing= lacks= window=
  temporary= loading= wanted= lines=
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
    --desktop)
      if [ "$system" = Darwin ]; then desktop; return; fi
      desktop_linux
      echo "Installation complete. Open Bloodthrall from the menu of applications, or run: bloodthrall-desktop"
      before
      return ;;
    --look) look "$2"; return ;;
    --get) lines=${6:-}; get "$2" "$3" "$4" "$5"; return ;;
    --put) put_ready "$2" "$3"; return ;;
    *) fail "unknown option: $1. The only one is --desktop." ;;
  esac
  here=$(dirname "$0") place=$app
  if [ -f "$0" ] && [ -f "$here/package.blood" ] && [ -f "$here/src/main.blood" ]; then build "$here"; else download bloodthrall; fi
  echo "Installation complete. Run: bloodthrall"
  before
}

# What is left to do before opening it.
before() {
  [ -z "$lacks" ] || printf '\nBefore that:\n%s\n\n' "$lacks"
  case ":$PATH:" in
    *":$bin:"*) ;;
    *) printf 'Add %s to your PATH first:\n  echo '\''export PATH="$HOME/.local/bin:$PATH"'\'' >> ~/%s && exec "$SHELL"\n' "$bin" "$profile" ;;
  esac
}

main "$@"
