#!/bin/bash
set -euo pipefail
. "$(dirname "$0")/scripts/macos-location.sh"
destination=${1:-"$(kuropet_install_dir)"}
case "$destination" in /*) ;; *) echo "Specify an absolute install directory." >&2; exit 1 ;; esac
app="$destination/KuroPet.app"
[ ! -L "$app" ] || { echo "The application path is a symbolic link." >&2; exit 1; }
[ -d "$app" ] || { echo "KuroPet is absent from $destination."; exit 0; }
id=$(/usr/libexec/PlistBuddy -c 'Print CFBundleIdentifier' "$app/Contents/Info.plist")
[ "$id" = org.kuropet.desktop ] || { echo "Unexpected application identifier." >&2; exit 1; }
if pgrep -qx KuroPet; then echo "Quit KuroPet from its menu before uninstalling." >&2; exit 1; fi
agent="$HOME/Library/LaunchAgents/org.kuropet.desktop.plist"
if [ -f "$agent" ]; then
  launchctl bootout "gui/$(id -u)/org.kuropet.desktop" 2>/dev/null || true
  rm "$agent"
fi
rm -r "$app"
echo "Removed KuroPet. Settings and pet packs are preserved."
