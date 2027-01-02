#!/bin/sh
# Signs a release, so that Bloodthrall can tell that an update comes from its author.
#
#   scripts/sign.sh key        makes the key, once. It asks for a password, twice.
#   scripts/sign.sh <folder>   writes the list of the files of that folder, and signs it.
#                              `scripts/release.sh` does it at the end.
#
# The key is a file outside the repository, `~/.config/bloodthrall-release/signing-key.pem`, or the
# one in `BLOODTHRALL_SIGNING_KEY`. Keep a copy of it, and its password somewhere else: without
# them, the copies already installed cannot be updated from inside. Whoever has both can sign an
# update. It is only for Bloodthrall: do not use the key of another program.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd -P)
key=${BLOODTHRALL_SIGNING_KEY:-$HOME/.config/bloodthrall-release/signing-key.pem}
openssl=/usr/bin/openssl

fail() { echo "sign.sh: $1" >&2; exit 1; }
# The public half of the key, as `install.sh` has it.
public() { "$openssl" pkey -in "$key" -pubout | sed '1d;$d' | tr -d '\n'; }

if [ "${1:-}" = key ]; then
  [ ! -e "$key" ] || fail "$key already exists. It was not changed."
  umask 077
  mkdir -p "$(dirname "$key")"
  "$openssl" genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -pkeyopt ec_param_enc:named_curve -aes-256-cbc -out "$key"
  echo "The key is in $key. To read its public half, type the password again."
  line=$(public)
  [ -n "$line" ] || fail "the public half could not be read."
  printf '\nPut this line in install.sh, in place of the empty one:\n\nrelease_key=%s\n' "$line"
  exit
fi

folder=${1:?the folder of the release, or: key}
version=$(sed -n 's/^ *version: "\(.*\)"$/\1/p' "$root/package.blood")
blood=$(sed -n 's/^needs=//p' "$root/install.sh")
expected=$(sed -n 's/^release_key=//p' "$root/install.sh")
[ -n "$version" ] && [ -n "$blood" ] || fail "package.blood or install.sh could not be read."
notes=$root/NOTES.txt
[ "$(head -1 "$notes")" = "Bloodthrall $version" ] || fail "the first line of NOTES.txt has to be: Bloodthrall $version"

cd "$folder"
rm -f SHA256SUMS.txt SHA256SUMS.txt.sig
tail -n +2 "$notes" | sed '1{/^$/d;}' > NOTES.txt
# Bloodthrall leaves out the rest, and cuts what is longer.
[ -z "$(LC_ALL=C tr -d '\n\040-\176' < NOTES.txt)" ] || fail "NOTES.txt has to be in plain letters (ASCII), without tabs."
[ "$(wc -c < NOTES.txt)" -le 4000 ] && [ "$(wc -l < NOTES.txt)" -le 60 ] && awk 'length > 400 { exit 1 }' NOTES.txt \
  || fail "NOTES.txt is too long: 4000 letters, 60 lines and 400 letters in each are the most."
sums="shasum -a 256"
command -v shasum >/dev/null 2>&1 || sums=sha256sum
{
  echo "# Bloodthrall $version"
  echo "# Blood $blood"
  for file in bloodthrall-*.tar.gz bloodthrall-*.dmg; do
    [ ! -e "$file" ] || echo "# Size $file $(($(wc -c < "$file")))"
  done
  for file in NOTES.txt bloodthrall-*.tar.gz bloodthrall-*.dmg; do [ ! -e "$file" ] || $sums "$file"; done
} > list
mv list SHA256SUMS.txt

if [ -z "$expected" ]; then
  echo "Not signed: release_key is empty in install.sh, so no copy of this version will update itself."
  exit
fi
[ -r "$key" ] || fail "there is no key in $key. The list is not signed."
"$openssl" dgst -sha256 -sign "$key" -out signature SHA256SUMS.txt
{ echo "-----BEGIN PUBLIC KEY-----"; echo "$expected" | fold -w 64; echo "-----END PUBLIC KEY-----"; } > public
"$openssl" dgst -sha256 -verify public -signature signature SHA256SUMS.txt >/dev/null || { rm -f public signature; fail "the key is not the one whose public half is in install.sh. The list is not signed."; }
rm -f public
mv signature SHA256SUMS.txt.sig
echo "SHA256SUMS.txt is signed."
