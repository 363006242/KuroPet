# Code signing

KuroPet uses its own application identity `org.kuropet.desktop`. For a stable release, the macOS Developer ID certificate, notarization credentials and Windows Authenticode credentials must be authorized for KuroPet and stored as protected GitHub Actions environment secrets.

The public release workflow verifies the signed artifacts, requires separate acceptance evidence for macOS ARM64, Windows 10 x64 and Windows 11 x64, and publishes the accepted bytes with SHA-256 checksums. See [the release runbook](docs/RELEASE.md).

Local preview packages can carry an ad-hoc macOS signature or an unsigned Windows installer. Use their test report to determine which platform and behaviors were exercised.
