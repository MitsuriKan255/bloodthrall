#!/bin/zsh -f
# Builds the files of a release in `.blood/release`. It publishes nothing.
set -eu
cd ${0:A:h:h}
out=$PWD/.blood/release
stage=$out/bloodthrall
rm -rf $out
mkdir -p $stage

~/.blood/bin/blood build --release
version=$(./bloodthrall --version 2>&1)
grep -q "version: \"$version\"" package.blood || { print -u2 "package.blood and src/types.blood have different versions."; exit 1 }
# The system cannot tell who signed it, only that it has not changed.
codesign --verify --strict ./bloodthrall

cp -R bloodthrall bin share LICENSE TRADEMARKS.md README.md $stage/
# The program carries parts of Blood and of AWS-LC, whose licenses must go with it.
licenses=$stage/licenses
mkdir $licenses
cp ~/.blood/default/LICENSE $licenses/LICENSE.blood
cp ~/.blood/default/THIRD-PARTY-NOTICES.md ~/.blood/default/UNICODE-LICENSE.txt $licenses/
native=(~/.cache/blood/v1/pkgs/native/*/licenses/LICENSE.aws-lc(N))
(( $#native )) || { print -u2 "The license of AWS-LC was not found in Blood's cache."; exit 1 }
cp ${native[1]:h}/* $licenses/

find $stage -name .DS_Store -delete
# The home folder of whoever builds it must not travel in the files.
if grep -rlaF -- $HOME $stage; then print -u2 "The files above contain your home folder."; exit 1; fi
cd $out
COPYFILE_DISABLE=1 tar --no-xattrs --no-mac-metadata --uid 0 --gid 0 --uname root --gname wheel -czf bloodthrall-macos-arm64.tar.gz bloodthrall
shasum -a 256 bloodthrall-macos-arm64.tar.gz > SHA256SUMS.txt
print "Bloodthrall $version is ready in $out"
