#!/bin/zsh -f
# Builds the files of a release in `.blood/release`, and signs their list with `sign.sh`. It
# publishes nothing. It runs on a Mac, and needs Docker to build the ones for Linux. `release.sh
# linux` only makes those, and with `linux-arm64` or `linux-x86_64`, only the ones of that processor.
set -eu
cd ${0:A:h:h}
only=${1-}
out=$PWD/.blood/release
rm -rf $out
mkdir -p $out

version=$(sed -n 's/^ *version: "\(.*\)"$/\1/p' package.blood)
grep -q "version: \"$version\"" desktop/package.blood || { print -u2 "package.blood and desktop/package.blood have different versions."; exit 1 }

# pack NAME PROGRAM BLOOD CACHE: the files of a release around one program. The program carries
# parts of Blood and of AWS-LC, whose licenses must go with it.
pack() {
  local stage=$out/$1/bloodthrall
  local licenses=$stage/licenses
  mkdir -p $licenses
  cp -R bin share install.sh LICENSE TRADEMARKS.md README.md $stage/
  cp $2 $stage/bloodthrall
  cp $3/LICENSE $licenses/LICENSE.blood
  cp $3/THIRD-PARTY-NOTICES.md $3/UNICODE-LICENSE.txt $licenses/
  local native=($4/v1/pkgs/native/*/licenses/LICENSE.aws-lc(N))
  (( $#native )) || { print -u2 "The license of AWS-LC was not found in Blood's cache."; exit 1 }
  cp ${native[1]:h}/* $licenses/
  archive $1 bloodthrall
}

# archive NAME FOLDER: makes the file of a release from a folder that is ready.
archive() {
  local stage=$out/$1/$2
  find $stage -name .DS_Store -delete
  # The home folder of whoever builds it must not travel in the files.
  if grep -rlaF -- $HOME $stage; then print -u2 "The files above contain your home folder."; exit 1; fi
  COPYFILE_DISABLE=1 tar --no-xattrs --no-mac-metadata --uid 0 --gid 0 --uname root --gname wheel -C $out/$1 -czf $out/$2-$1.tar.gz $2
}

# pack_window NAME FROM: the files of Bloodthrall Desktop for Linux, with what `pack` left inside.
pack_window() {
  local stage=$out/$1/bloodthrall-desktop
  mkdir -p $stage/bin $stage/Resources
  cp $2/window $stage/bin/Bloodthrall
  cp desktop/linux/bloodthrall-desktop $stage/bin/
  cp desktop/linux/bloodthrall.desktop LICENSE TRADEMARKS.md $stage/
  cp desktop/icons.ttf desktop/icon.png $stage/Resources/
  cp -R $out/$1/bloodthrall $stage/Resources/
  cp desktop/logos/LICENSE $stage/Resources/bloodthrall/licenses/LICENSE.lobe-icons
  cp desktop/linux/LICENSE.wgpu-native $stage/Resources/bloodthrall/licenses/
  archive $1 bloodthrall-desktop
}

if [[ -z $only ]]; then
  ~/.blood/bin/blood build --release
  [[ $(./bloodthrall --version 2>&1) == $version ]] || { print -u2 "package.blood and src/types.blood have different versions."; exit 1 }
  # The system cannot tell who signed it, only that it has not changed.
  codesign --verify --strict ./bloodthrall
  zsh scripts/desktop.sh
  cp .blood/desktop/bloodthrall-desktop-macos-arm64.dmg $out/
  pack macos-arm64 ./bloodthrall ~/.blood/default ~/.cache/blood
fi

# One after another: each takes several GB of memory. The one of the other processor is emulated.
for name platform in linux-arm64 linux/arm64 linux-x86_64 linux/amd64; do
  [[ $name == $only* ]] || continue
  docker build -q --platform $platform -t bloodthrall-release:$name -f scripts/linux.Dockerfile scripts >/dev/null
  mkdir -p $out/$name/from
  # The program has to run on any processor of its kind, not only on ones like this.
  git ls-files -co --exclude-standard -z | xargs -0 tar --no-xattrs --no-mac-metadata -cf - \
    | docker run --rm -i --platform $platform -e BLOOD_CPU=generic -v $out/$name/from:/out bloodthrall-release:$name sh -euc '
      mkdir src && tar -xf - -C src && cd src
      ~/.blood/bin/blood build --release
      [ "$(./bloodthrall --version)" = "'$version'" ]
      cp bloodthrall /out/program
      (cd desktop && BLOOD_CC=clang-19 ~/.blood/bin/blood build --release -o /out/window)
      strip /out/window
      cp -RL ~/.blood/default/LICENSE ~/.blood/default/THIRD-PARTY-NOTICES.md ~/.blood/default/UNICODE-LICENSE.txt /out/
      cd ~/.cache/blood && mkdir -p /out/cache && cp -R --parents v1/pkgs/native/*/licenses /out/cache/'
  pack $name $out/$name/from/program $out/$name/from $out/$name/from/cache
  pack_window $name $out/$name/from
done

if [[ -n $only ]]; then
  print "The files for $only are in $out. They are only a part of a release, so there is no list of them."
  exit
fi
# It asks for the password of the key. If it fails, it can be repeated without building again.
sh scripts/sign.sh $out
print "Bloodthrall $version is ready in $out. Publish all the files that are not folders, with the tag v$version."
