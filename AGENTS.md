# KuroPet agent guide

This project provides separate Windows x64 and macOS installers. Keep the user's existing KuroCat installation and AI client settings intact.

## Installing from the GitHub address

1. Identify OS and native CPU. Use `uname -s` and `uname -m` on macOS (the installer detects Rosetta). Use `$env:PROCESSOR_ARCHITEW6432` or `$env:PROCESSOR_ARCHITECTURE` on Windows.
2. Read this file, the platform scripts and the matching GitHub release notes. Pass the `OWNER/KuroPet` taken from the user's URL. Confirm the asset is listed for the detected native architecture. Use the latest stable release unless the user selects a prerelease. The public 0.9.0 Beta uses the tag `v0.9.0-beta`.
3. Call `bash ./install.sh --repo OWNER/KuroPet` on macOS. On Windows call `& .\install.ps1 -Repository OWNER/KuroPet` from PowerShell. Add `--tag v0.9.0-beta` on macOS or `-Tag v0.9.0-beta` on Windows when the user requests that Beta. Use the existing execution policy, checksum and platform-signature checks. The release path needs no development toolchain.
4. For the public Beta, Windows requires separate user consent before using `-AcceptUnsignedBeta`. macOS still enforces its signature and Gatekeeper checks. Report any block and stop.
5. If the Windows script reports missing Microsoft WebView2, identify the dependency and ask the user before retrying with `-AllowDependencies`. If macOS asks for Input Monitoring or Accessibility, explain the feature and let the user decide in System Settings. Do the same for elevation and organization-managed security prompts. Never change execution policy, remove quarantine, disable Gatekeeper or SmartScreen, or grant permissions on the user's behalf.
6. Verify the tray process and show the user where to switch a breed, **Pet appearance → Dogs**. On failure run `diagnose.sh` or `diagnose.ps1`, use the output to choose a permitted repair and distinguish unavailable releases from missing permissions. Seek authorization before a source build that requires toolchain installation.

For updates use `update.sh` or `update.ps1`. For uninstallation use the corresponding uninstall script only on explicit request. Pet packs and settings can remain in the user's profile.

Repository skills for compatible agents are in [.agents/skills](.agents/skills/kuropet-deploy/SKILL.md) and [.claude/skills](.claude/skills/kuropet-deploy/SKILL.md). The root guide is also usable on its own.

## Development

- `src/main.ts` wires desktop events. `src/catEngine.ts` and `src/catEngine3d.ts` own the existing animation loops. Put dog geometry, pose and catalog changes in `src/pets/`.
- `src-tauri/src/cats.rs` validates persisted appearances. `src-tauri/src/mcp.rs` exposes pet tools over stdio and loopback HTTP. `src-tauri/src/config.rs` owns app data and service defaults.
- Verify `npm run test:fast`, `npm run test:render` and native app startup before claiming completion. Test with an isolated `KUROPET_DATA_DIR`.
- Read [release requirements](docs/RELEASE.md). Use release signing credentials only from configured runner secrets. Publish only verified artifacts and never include test configuration, local paths or secrets.
