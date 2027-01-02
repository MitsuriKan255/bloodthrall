#!/bin/zsh -f
# Builds Bloodthrall Desktop in `.blood/desktop/Bloodthrall.app`, with the program inside, and the disk
# image of its release next to it. It publishes and installs nothing. macOS only.
set -eu
cd ${0:A:h:h}
app=$PWD/.blood/desktop/Bloodthrall.app
inside=$app/Contents/Resources/bloodthrall
python3 tests/skills.py
rm -rf $app
mkdir -p $app/Contents/MacOS $inside/licenses

~/.blood/bin/blood build --release
version=$(./bloodthrall --version)
(cd desktop && ~/.blood/bin/blood build --release -o $app/Contents/MacOS/Bloodthrall)
grep -q "version: \"$version\"" package.blood && grep -q "version: \"$version\"" desktop/package.blood \
  || { print -u2 "package.blood, desktop/package.blood and src/types.blood have different versions."; exit 1 }

cp -R bin share install.sh LICENSE TRADEMARKS.md bloodthrall $inside/
# Both programs carry parts of Blood and of AWS-LC, whose licenses must go with them.
cp ~/.blood/default/LICENSE $inside/licenses/LICENSE.blood
cp ~/.blood/default/THIRD-PARTY-NOTICES.md ~/.blood/default/UNICODE-LICENSE.txt $inside/licenses/
native=(${XDG_CACHE_HOME:-$HOME/.cache}/blood/v1/pkgs/native/*/licenses/LICENSE.aws-lc(N) ~/.cache/blood/v1/pkgs/native/*/licenses/LICENSE.aws-lc(N))
(( $#native )) || { print -u2 "The license of AWS-LC was not found in Blood's cache."; exit 1 }
cp ${native[1]:h}/* $inside/licenses/
# The logos of the providers, which the window reads from its own Resources.
cp desktop/icons.ttf $app/Contents/Resources/
cp desktop/logos/LICENSE $inside/licenses/LICENSE.lobe-icons
cp share/catalog/SUPERPOWERS-LICENSE.txt $inside/licenses/LICENSE.superpowers

icons=$PWD/.blood/desktop/icon.iconset
rm -rf $icons && mkdir $icons
for size in 16 32 128 256 512; do
  sips -z $size $size desktop/icon.png --out $icons/icon_${size}x${size}.png >/dev/null
  sips -z $((size * 2)) $((size * 2)) desktop/icon.png --out $icons/icon_${size}x${size}@2x.png >/dev/null
done
iconutil -c icns $icons -o $app/Contents/Resources/Bloodthrall.icns
rm -rf $icons

cat > $app/Contents/Info.plist <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>Bloodthrall</string>
  <key>CFBundleDisplayName</key><string>Bloodthrall</string>
  <key>CFBundleIdentifier</key><string>dev.pages.bloodthrall.desktop</string>
  <key>CFBundleExecutable</key><string>Bloodthrall</string>
  <key>CFBundleIconFile</key><string>Bloodthrall</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>$version</string>
  <key>CFBundleVersion</key><string>$version</string>
  <key>LSMinimumSystemVersion</key><string>$(otool -l $app/Contents/MacOS/Bloodthrall | awk '/minos/ { print $2; exit }')</string>
  <key>LSApplicationCategoryType</key><string>public.app-category.developer-tools</string>
  <key>NSHighResolutionCapable</key><true/>
  <key>NSHumanReadableCopyright</key><string>MIT License</string>
</dict></plist>
EOF
plutil -lint -s $app/Contents/Info.plist
find $app -name .DS_Store -delete
xattr -cr $app
# The home folder of whoever builds it must not travel in the files.
if grep -rlaF -- $HOME $app; then print -u2 "The files above contain your home folder."; exit 1; fi
# Signed by nobody: the system only knows that it has not changed.
codesign --force --sign - $inside/bloodthrall
codesign --force --sign - $app
codesign --verify --strict --deep $app

image=$PWD/.blood/desktop/image
rm -rf $image && mkdir $image
ditto $app $image/Bloodthrall.app
ln -s /Applications $image/Applications
hdiutil create -quiet -ov -volname Bloodthrall -srcfolder $image -fs HFS+ -format UDZO .blood/desktop/bloodthrall-desktop-macos-arm64.dmg
rm -rf $image
print "Bloodthrall Desktop $version is ready in $app"
