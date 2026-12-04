#!/bin/bash
set -euo pipefail
app=${1:?Path to KuroPet.app required}
output=${2:?Absolute .dmg path required}
case "$output" in /*.dmg) ;; *) echo "Use an absolute .dmg output path." >&2; exit 1 ;; esac
[ -d "$app" ] || { echo "App bundle is missing." >&2; exit 1; }
stage=$(mktemp -d "${TMPDIR:-/tmp}/kuropet-dmg.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT
ditto "$app" "$stage/KuroPet.app"
ln -s /Applications "$stage/Applications"
hdiutil create -srcfolder "$stage" -volname KuroPet -format UDZO "$output"
hdiutil verify "$output"
