# Locate the normal per-user installation, then the default Finder drop target.
kuropet_install_dir() {
  if [ -e "$HOME/Applications/KuroPet.app" ] || [ -L "$HOME/Applications/KuroPet.app" ]; then
    printf '%s\n' "$HOME/Applications"
  elif [ -e /Applications/KuroPet.app ] || [ -L /Applications/KuroPet.app ]; then
    printf '%s\n' /Applications
  else
    printf '%s\n' "$HOME/Applications"
  fi
}
