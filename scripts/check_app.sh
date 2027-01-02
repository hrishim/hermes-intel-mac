#!/usr/bin/env bash
# Check a finished build. Usage: TAG=<version> COMMIT=<Hermes commit> check_app.sh <release folder> [--launch]
set -euo pipefail
rel="$1"
fail() { echo "FAILED: $1" >&2; exit 1; }

apps=("$rel"/mac/*.app); zips=("$rel"/*-mac-x64.zip)
[ ${#apps[@]} -eq 1 ] && [ -d "${apps[0]}" ] || fail "expected one app in $rel/mac"
[ ${#zips[@]} -eq 1 ] && [ -f "${zips[0]}" ] || fail "expected one Intel zip in $rel"
app="${apps[0]}"
exe="$app/Contents/MacOS/$(/usr/libexec/PlistBuddy -c 'Print :CFBundleExecutable' "$app/Contents/Info.plist")"
tools="$app/Contents/Resources/agent-payload/tools"
info() { /usr/libexec/PlistBuddy -c "Print :$1" "$app/Contents/Info.plist"; }
name="Hermes Agent ${COMMIT:0:7}"
[ "$(basename "$app")" = "$name.app" ] && [ "$(info CFBundleName)" = "$name" ] || fail "the app name is $(info CFBundleName)"
[ "$(info CFBundleIdentifier)" = "com.nousresearch.hermes-bundled-intel" ] || fail "the app id is $(info CFBundleIdentifier)"
[ "$(info CFBundleShortVersionString)" = "${TAG#v}" ] || fail "the app version is $(info CFBundleShortVersionString), not ${TAG#v}"

file "$exe" | grep -q x86_64 || fail "the app is not an Intel build"
[ -d "$tools" ] || fail "the tools folder is missing"
[ -z "$(find "$tools" -maxdepth 1 -name 'bws*')" ] || fail "bws is in the app and may not be shared"
py=("$tools"/python-*/bin/python3)
"${py[0]}" -I -c 'import platform; assert platform.machine() == "x86_64"' || fail "the bundled Python does not run"
unzip -tq "${zips[0]}" >/dev/null || fail "the zip is damaged"
[ "$(stat -f %z "${zips[0]}")" -lt 2147483648 ] || fail "the zip is over GitHub's 2 GB limit"
echo "Files look right"

# Only for the GitHub machine. Starting Hermes writes to the user's own Hermes folder.
if [ "${2:-}" = "--launch" ]; then
  [ "${GITHUB_ACTIONS:-}" = "true" ] || fail "--launch is only for GitHub's machine"
  "$exe" >launch.log 2>&1 & pid=$!
  sleep 45
  if kill -0 "$pid" 2>/dev/null; then
    echo "The app started and stayed open for 45 seconds"; kill "$pid" || true
  else
    tail -40 launch.log; fail "the app closed by itself"
  fi
fi
