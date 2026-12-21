#!/bin/bash
# Signs AirBridge.app built with CODE_SIGNING_ALLOWED=NO: tools/release/sign_macos.sh AirBridge.app [identity]
# Without an identity the signature is ad hoc, and macOS asks for Accessibility again after every update. With the same
# self-signed certificate every time ("AirBridge", see docs/releasing.md) it remembers.
set -euo pipefail
APP=${1:?}; ID=${2:--}; cd "$(dirname "$0")/../.."
sign() { codesign --force --options runtime --timestamp=none --sign "$ID" ${2:+--entitlements "$2"} "$1"; }
find "$APP" -name embedded.provisionprofile -delete
# adb has to be able to run, or Pro mirroring says its tools are missing (#55): make sure, whatever the copy lost on the way.
find "$APP/Contents" \( -path '*/Resources/adb' -o -path '*/ProMirror/*/adb' \) -exec chmod 755 {} +
while IFS= read -r -d '' f; do sign "$f"; done < <(find "$APP/Contents" \( -name '*.dylib' -o -name '*.framework' -o -path '*/Resources/adb' -o -path '*/ProMirror/*/adb' \) -print0)
sign "$APP/Contents/PlugIns/AirBridgeShare.appex" macOS/AirBridgeShare.entitlements
for w in "$APP"/Contents/PlugIns/*Widgets*.appex; do sign "$w" macOS/AirBridgeWidgets.entitlements; done
sign "$APP" macOS/AirBridge.entitlements
codesign --verify --deep --strict "$APP"
for a in $(find "$APP/Contents" \( -path '*/Resources/adb' -o -path '*/ProMirror/*/adb' \)); do [ -x "$a" ] || { echo "$a can't run" >&2; exit 1; }; done
echo "signed ($ID)"
