#!/bin/bash
set -u
. "$(dirname "$0")/scripts/macos-location.sh"
printf 'OS=%s ARCH=%s\n' "$(uname -s)" "$(uname -m)"
if [ "$(uname -s)" != Darwin ]; then echo "Use diagnose.ps1 on Windows."; exit 1; fi
printf 'macOS=%s\n' "$(sw_vers -productVersion)"
for command in curl shasum hdiutil codesign spctl; do
  if command -v "$command" >/dev/null; then echo "$command=present"; else echo "$command=missing"; fi
done
app=${1:-"$(kuropet_install_dir)/KuroPet.app"}
if [ -d "$app" ]; then
  /usr/libexec/PlistBuddy -c 'Print CFBundleIdentifier' "$app/Contents/Info.plist" || true
  if codesign --verify --deep --strict "$app" 2>/dev/null; then echo 'signature=valid'; else echo 'signature=invalid'; fi
  if spctl --assess --type execute "$app" 2>/dev/null; then echo 'gatekeeper=approved'; else echo 'gatekeeper=not-approved'; fi
else
  echo 'application=absent'
fi
if pgrep -qx KuroPet; then echo 'process=running'; else echo 'process=not-running'; fi
if lsof -n -iTCP:28430 -sTCP:LISTEN >/dev/null 2>&1; then echo 'MCP-port=occupied'; else echo 'MCP-port=free'; fi
echo 'If global typing does not animate, check KuroPet under System Settings → Privacy & Security → Input Monitoring and Accessibility. Grant access only if wanted.'
