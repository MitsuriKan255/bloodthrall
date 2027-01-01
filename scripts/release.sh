#!/bin/zsh -f
# Builds the files of a release in `.blood/release`. It publishes nothing. It runs on a Mac, and
# needs Docker to build the ones for Linux.
set -eu
cd ${0:A:h:h}
out=$PWD/.blood/release
rm -rf $out
mkdir -p $out

~/.blood/bin/blood build --release
version=$(./bloodthrall --version 2>&1)
grep -q "version: \"$version\"" package.blood || { print -u2 "package.blood and src/types.blood have different versions."; exit 1 }
# The system cannot tell who signed it, only that it has not changed.
codesign --verify --strict ./bloodthrall

# pack NAME PROGRAM BLOOD CACHE: the files of a release around one program. The program carries
# parts of Blood and of AWS-LC, whose licenses must go with it.
pack() {
  local stage=$out/$1/bloodthrall
  local licenses=$stage/licenses
  mkdir -p $licenses
  cp -R bin share LICENSE TRADEMARKS.md README.md $stage/
  cp $2 $stage/bloodthrall
  cp $3/LICENSE $licenses/LICENSE.blood
  cp $3/THIRD-PARTY-NOTICES.md $3/UNICODE-LICENSE.txt $licenses/
  local native=($4/v1/pkgs/native/*/licenses/LICENSE.aws-lc(N))
  (( $#native )) || { print -u2 "The license of AWS-LC was not found in Blood's cache."; exit 1 }
  cp ${native[1]:h}/* $licenses/
  find $stage -name .DS_Store -delete
  # The home folder of whoever builds it must not travel in the files.
  if grep -rlaF -- $HOME $stage; then print -u2 "The files above contain your home folder."; exit 1; fi
  COPYFILE_DISABLE=1 tar --no-xattrs --no-mac-metadata --uid 0 --gid 0 --uname root --gname wheel -C $out/$1 -czf $out/bloodthrall-$1.tar.gz bloodthrall
}

zsh scripts/desktop.sh
cp .blood/desktop/bloodthrall-desktop-macos-arm64.dmg $out/

pack macos-arm64 ./bloodthrall ~/.blood/default ~/.cache/blood

# One after another: each takes several GB of memory. The one of the other processor is emulated.
for name platform in linux-arm64 linux/arm64 linux-x86_64 linux/amd64; do
  docker build -q --platform $platform -t bloodthrall-release:$name -f scripts/linux.Dockerfile scripts >/dev/null
  mkdir -p $out/$name/from
  # The program has to run on any processor of its kind, not only on ones like this.
  git ls-files -co --exclude-standard -z | xargs -0 tar --no-xattrs --no-mac-metadata -cf - \
    | docker run --rm -i --platform $platform -e BLOOD_CPU=generic -v $out/$name/from:/out bloodthrall-release:$name sh -euc '
      mkdir src && tar -xf - -C src && cd src
      ~/.blood/bin/blood build --release
      [ "$(./bloodthrall --version)" = "'$version'" ]
      cp bloodthrall /out/program
      cp -RL ~/.blood/default/LICENSE ~/.blood/default/THIRD-PARTY-NOTICES.md ~/.blood/default/UNICODE-LICENSE.txt /out/
      cd ~/.cache/blood && mkdir -p /out/cache && cp -R --parents v1/pkgs/native/*/licenses /out/cache/'
  pack $name $out/$name/from/program $out/$name/from $out/$name/from/cache
done

cd $out
shasum -a 256 bloodthrall-*.(tar.gz|dmg) > SHA256SUMS.txt
print "Bloodthrall $version is ready in $out"
