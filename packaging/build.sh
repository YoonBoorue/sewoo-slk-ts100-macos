#!/bin/bash
# Build on macOS. No signing credentials are required for the unsigned installer.
set -eu
version=${1:?Pass the numeric release version, for example 1.0.0}
[[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || exit 2
cd "$(dirname "$0")/.."
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
filter_dir="$stage/root/Library/Printers/SEWOOOpen/SLKTS100"
ppd_dir="$stage/root/Library/Printers/PPDs/Contents/Resources"
mkdir -p "$filter_dir" "$ppd_dir" dist
filter="$filter_dir/rastertots100"
xcrun clang -O2 -Wall -Wextra -arch x86_64 -mmacosx-version-min=10.13 rastertots100.c -lcups -lm -o "$stage/intel"
xcrun clang -O2 -Wall -Wextra -arch arm64 -mmacosx-version-min=11.0 rastertots100.c -lcups -lm -o "$stage/apple"
xcrun lipo -create "$stage/intel" "$stage/apple" -output "$filter"
codesign --force --sign - --identifier io.github.yoonboorue.slk-ts100.filter "$filter"
xcrun lipo -verify_arch x86_64 arm64 "$filter"
codesign --verify --all-architectures --strict "$filter"
chmod 755 "$filter"
install -m 644 SEWOO-SLK-TS100-Open.ppd "$ppd_dir/"
pkgbuild --root "$stage/root" --ownership recommended --install-location / \
  --identifier io.github.yoonboorue.slk-ts100.driver --version "$version" "$stage/driver.pkg"
cat > "$stage/distribution.xml" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<installer-gui-script minSpecVersion="2">
  <title>세우 SLK-TS100 프린터 드라이버 / SEWOO SLK-TS100 Printer Driver</title>
  <options customize="never" hostArchitectures="x86_64,arm64"/>
  <domains enable_localSystem="true" enable_currentUserHome="false" enable_anywhere="false"/>
  <choices-outline><line choice="driver"/></choices-outline>
  <choice id="driver" visible="false"><pkg-ref id="io.github.yoonboorue.slk-ts100.driver"/></choice>
  <pkg-ref id="io.github.yoonboorue.slk-ts100.driver" version="$version">driver.pkg</pkg-ref>
</installer-gui-script>
EOF
productbuild --distribution "$stage/distribution.xml" --package-path "$stage" "dist/SEWOO-SLK-TS100-macOS.pkg"
