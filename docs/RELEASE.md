# KuroPet release runbook

## Local development

Use Node.js 24 and stable Rust. Windows requires Visual Studio C++ Build Tools and WebView2. macOS requires Xcode Command Line Tools. Linux and Android source are inherited from upstream and are outside this desktop release matrix.

```sh
npm ci
npm run test:fast
npx playwright-core install chromium
npm run test:render
npm run tauri:dev
```

## Native acceptance

Finish the appearance review first. Record its approval in `docs/art-review-stage.json` after the owner explicitly accepts the appearance, then verify the finished animations and desktop behavior.

Test the exact release-source revision on macOS Apple Silicon, Windows 10 x64 and Windows 11 x64 before a stable tag is published. Test Intel on an actual Intel runner or system before adding it as a release platform. For each supported desktop, run a clean install, upgrade and uninstall, run both render modes, check global input with appropriate permissions, and test the original cast, switching, pet pack import, cursor, keyboard, petting, sleep, AI-client linking and coexistence with upstream KuroCat. Document the observed system and artifact SHA-256 in `docs/acceptance/vX.Y.Z.json`; see [the checklist template](acceptance-example.json).

CI builds native macOS ARM64 and Windows x64, runs Rust and real-engine browser tests, and checks MCP through the native executable. The Windows runner uses Windows Server. It supplements the Windows 10/11 checks. To build and run the Intel preview job, set `BUILD_MACOS_INTEL=true` in repository variables.

## Signing and publication

1. Update version in the npm manifest and lock, Rust manifest and lock, and Tauri config. Update the changelog, release notes and third-party notices. Check the public source tree and media for secrets, personal paths, attribution and redistribution rights.
2. Configure protected GitHub environments `release-signing` and `release` with maintainers as required reviewers. Store Apple Developer ID / notarization credentials and authorized Windows Authenticode signing credentials as environment secrets. The secret names appear in the workflow. Preview builds do not need signing secrets.
3. Run the workflow on the reviewed source revision with **sign_candidate** enabled. Download the two signed artifacts from that successful run and record its run ID. Complete native acceptance using those exact files. Commit only the acceptance JSON on top of the candidate source, create the matching stable tag, then dispatch the workflow on the tag with **publish** enabled and the candidate run ID. The publish job verifies the source relationship and accepted SHA-256 values before uploading the original signed bytes.
4. Confirm Releases lists both platform packages, the source archive, `SHA256SUMS` and bilingual instructions. Re-download each public asset and compare its SHA-256. Test the deployment scripts against that release in a fresh profile.

## Local packages

```sh
APPLE_SIGNING_IDENTITY=- npm run tauri -- build --ci --target aarch64-apple-darwin --bundles app
bash scripts/package-macos.sh src-tauri/target/aarch64-apple-darwin/release/bundle/macos/KuroPet.app "$PWD/KuroPet-macos-arm64.dmg"
npm run tauri -- build --ci --target x86_64-pc-windows-msvc --bundles nsis
```

Build Windows on Windows for a stable release. A cross-built NSIS package is useful for review and requires native Windows validation. An ad-hoc-signed macOS app is for local verification and lacks Developer ID notarization.

References: [Tauri Windows installer](https://v2.tauri.app/distribute/windows-installer/) and [GitHub runner platforms](https://docs.github.com/en/actions/reference/runners/github-hosted-runners).
