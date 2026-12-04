#!/bin/bash
set -euo pipefail
. "$(dirname "$0")/scripts/macos-location.sh"

usage() {
  echo "Usage: ./install.sh --repo OWNER/KuroPet [--tag v1.0.0] [--dir /absolute/path] [--no-launch]"
}
die() { printf 'KuroPet: %s\n' "$*" >&2; exit 1; }
repo=${KUROPET_REPOSITORY:-363006242/KuroPet}
tag=
destination=$(kuropet_install_dir)
launch=1
while [ "$#" -gt 0 ]; do
  case "$1" in
    --repo) [ "$#" -ge 2 ] || die "Missing repository."; repo=$2; shift ;;
    --tag) [ "$#" -ge 2 ] || die "Missing tag."; tag=$2; shift ;;
    --dir) [ "$#" -ge 2 ] || die "Missing install directory."; destination=$2; shift ;;
    --no-launch) launch=0 ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; die "Unknown argument $1";;
  esac
  shift
done
[ "$(uname -s)" = Darwin ] || die "This installer requires macOS. On Windows, run install.ps1."
case "$destination" in /*) ;; *) die "The install directory must be an absolute path." ;; esac
if [ "$(/usr/sbin/sysctl -in sysctl.proc_translated 2>/dev/null || echo 0)" = 1 ]; then
  machine=arm64
else
  machine=$(uname -m)
fi
case "$machine" in
  arm64) asset=KuroPet-macos-arm64.dmg ;;
  x86_64) asset=KuroPet-macos-x64.dmg ;;
  *) die "Unsupported architecture $machine." ;;
esac
if [ -z "$repo" ]; then
  remote=$(git -C "$(dirname "$0")" remote get-url origin 2>/dev/null || true)
  repo=$(printf '%s' "$remote" | sed -nE 's#^(https://github\.com/|git@github\.com:)([a-zA-Z0-9-]+/[a-zA-Z0-9_.-]+)$#\2#p')
  repo=${repo%.git}
fi
[[ $repo =~ ^[A-Za-z0-9-]+/[Kk][Uu][Rr][Oo][Pp][Ee][Tt]$ ]] || die "Specify --repo OWNER/KuroPet from the project's GitHub URL."
for command in curl shasum hdiutil ditto codesign spctl; do
  command -v "$command" >/dev/null || die "Missing macOS tool $command."
done
scratch=$(mktemp -d "${TMPDIR:-/tmp}/kuropet-install.XXXXXXXX")
mounted=0
locked=0
lock="$destination/.kuropet-install-lock"
staged=
target="$destination/KuroPet.app"
cleanup() {
  local status=$?
  if [ "$mounted" -eq 1 ]; then hdiutil detach "$scratch/mount" >/dev/null 2>&1 || true; fi
  if [ -n "$staged" ] && [ -d "$staged/previous.app" ] && [ ! -e "$target" ]; then
    mv "$staged/previous.app" "$target" || printf 'Previous app kept at %s\n' "$staged/previous.app" >&2
  fi
  if [ -n "$staged" ] && [ -d "$staged/previous.app" ] && [ "$status" -ne 0 ]; then
    printf 'Previous app kept at %s\n' "$staged/previous.app" >&2
  elif [ -n "$staged" ]; then
    rm -rf "$staged"
  fi
  if [ "$locked" -eq 1 ]; then rmdir "$lock" || true; fi
  rm -rf "$scratch"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

download() { curl --proto '=https' --proto-redir '=https' -fLsS --retry 2 --connect-timeout 15 --max-time 600 "$1" -o "$2"; }
if [ -z "$tag" ]; then
  download "https://api.github.com/repos/$repo/releases/latest" "$scratch/release.json" ||
    die "No stable release was found. Run diagnose.sh and check GitHub Releases."
  tag=$(/usr/bin/plutil -extract tag_name raw -o - "$scratch/release.json") || die "Invalid release response."
fi
[[ $tag =~ ^v[0-9]+\.[0-9]+\.[0-9]+(-beta(\.[0-9]+)?)?$ ]] || die "Expected a release tag, e.g. v0.9.0-beta or v1.0.0."
base="https://github.com/$repo/releases/download/$tag"
download "$base/SHA256SUMS" "$scratch/SHA256SUMS" || die "The release checksum file is unavailable."
download "$base/$asset" "$scratch/$asset" || die "No $asset for $tag. Check the release's platform list."
expected=$(awk -v wanted="$asset" '$2==wanted {print $1}' "$scratch/SHA256SUMS")
[[ $expected =~ ^[A-Fa-f0-9]{64}$ ]] || die "The release has no unique checksum for $asset."
actual=$(shasum -a 256 "$scratch/$asset" | awk '{print $1}')
[ "$(printf '%s' "$expected" | tr '[:upper:]' '[:lower:]')" = "$actual" ] || die "Checksum mismatch. Re-download from GitHub Releases."

mkdir "$scratch/mount"
hdiutil attach "$scratch/$asset" -mountpoint "$scratch/mount" -readonly -nobrowse >/dev/null || die "macOS could not mount the package."
mounted=1
app="$scratch/mount/KuroPet.app"
bundle_id() { /usr/libexec/PlistBuddy -c 'Print CFBundleIdentifier' "$1/Contents/Info.plist" 2>/dev/null; }
[ "$(bundle_id "$app")" = org.kuropet.desktop ] || die "Unexpected application identifier."
codesign --verify --deep --strict "$app" || die "Code signature verification failed."
spctl --assess --type execute "$app" || die "Gatekeeper did not approve the app. Obtain a notarized release."
mkdir -p "$destination" || die "Cannot create $destination. Choose a user-writable --dir."
mkdir "$lock" 2>/dev/null || die "Another KuroPet installer is active, or $destination is not writable."
locked=1
[ ! -L "$target" ] || die "The target application path is a symbolic link."
if [ -e "$target" ]; then
  [ "$(bundle_id "$target")" = org.kuropet.desktop ] || die "The target is occupied by a different app."
  if pgrep -qx KuroPet; then
    die "Quit KuroPet from its tray menu before replacing it."
  fi
fi
staged=$(mktemp -d "$destination/.kuropet-install.XXXXXXXX")
ditto "$app" "$staged/KuroPet.app"
if [ -e "$target" ]; then mv "$target" "$staged/previous.app"; fi
mv "$staged/KuroPet.app" "$target"
if [ "$launch" -eq 1 ]; then
  open "$target"
  for ((attempt=0; attempt<15; attempt++)); do
    if pgrep -qx KuroPet; then
      echo "KuroPet is running. Open the menu bar icon → Pet appearance → Dogs."
      echo "Enable Input Monitoring or Accessibility in System Settings only if you want global typing or mouse interactions."
      exit 0
    fi
    sleep 1
  done
  die "Installed, but startup was unconfirmed. Run diagnose.sh."
fi
printf 'Installed %s at %s\n' "$tag" "$target"
