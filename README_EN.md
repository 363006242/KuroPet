# KuroPet

[中文](README.md) · [Download 0.9.0 Beta](https://github.com/363006242/KuroPet/releases/tag/v0.9.0-beta) · [Contributing](CONTRIBUTING.md)

![KuroPet logo and two dogs captured from the app renderer](docs/media/beta-banner.webp)

KuroPet is a desktop companion app derived from [KuroCat](https://github.com/qianyiai/KuroCat). It adds Cream Teddy and White Westie alongside the original cats and DaFeiYu. A separate application ID, data directory and MCP port let it coexist with KuroCat.

![Live renderer recording of the dogs typing, tilting their heads, wagging and celebrating](docs/media/pets-live.gif)

This GIF was recorded from the actual desktop frontend running in Chromium with scripted input. See the [native Apple Silicon canvas capture](docs/media/native-preview.webp) and the [test report](docs/功能测试报告.md) for native checks and platform coverage.

## Download

Choose the package for your machine on the [Beta Release](https://github.com/363006242/KuroPet/releases/tag/v0.9.0-beta) page and compare its SHA-256 against `SHA256SUMS`.

| Platform | Asset | Signing |
| --- | --- | --- |
| Windows x64 | `KuroPet-windows-x64-setup.exe` | Unsigned |
| macOS Apple Silicon | `KuroPet-macos-arm64.dmg` | Ad hoc, unnotarized |
| macOS Intel | `KuroPet-macos-x64.dmg` if listed | Ad hoc, unnotarized |

Run the Windows installer or drag KuroPet out of the macOS disk image. Keep system and workplace protections enabled. Open **Pet appearance → Dogs** from the tray menu to choose a dog.

## Install with an AI agent

Send this prompt to Codex, Claude Code, WorkBuddy, Google Antigravity, Cursor or Gemini CLI.

> Install and start KuroPet 0.9.0 Beta from https://github.com/363006242/KuroPet. Read AGENTS.md, detect the operating system and processor, and verify the SHA-256 for the selected installer. Ask before using an unsigned installer, changing permissions, installing dependencies, or acting on a system security prompt. Keep all security protections enabled. Verify that the app is running and show me how to switch pets. If installation fails, run the project diagnostics and report the cause.

Release installs require no Rust, Node.js, Python or Blender. Beta signing status may cause automated installation to stop under local policy. [Agent deployment guide](AGENTS.md)

## Features and development

- Dogs have editable Blender sources and skinned 3D models. The 2D renderer uses gaze and pose atlases from those models.
- Dogs can type and click with short paws, track the pointer, tilt, wag, react to touch, rest, and celebrate when a connected agent finishes. Original KuroCat pets and MCP integration remain available.
- Choose High, Standard or Low Power from the tray. See the [native Apple Silicon canvas capture](docs/media/native-preview.webp) and the [test report](docs/功能测试报告.md), [asset guide](docs/宠物素材规范.md), [changelog](CHANGELOG.md) or [privacy notes](PRIVACY.md).
- Report bugs in [Issues](https://github.com/363006242/KuroPet/issues). Contributors can start with the [contribution guide](CONTRIBUTING.md) and the [Blender sources](art/pets/README.md).

Licensed under [MIT](LICENSE), with the original [KuroCat](https://github.com/qianyiai/KuroCat) copyright notice. Thanks to [KuroCat-Puppy](https://github.com/Kreston8/KuroCat-Puppy) for the design reference. [Third-party notices](THIRD_PARTY_NOTICES.md)
