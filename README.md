# KuroPet

[English](README_EN.md) · [下载 0.9.0 Beta](https://github.com/363006242/KuroPet/releases/tag/v0.9.0-beta) · [安装说明](docs/使用说明.md) · [贡献指南](CONTRIBUTING.md)

![KuroPet 项目图标与两只狗在应用渲染器中的 3D 画面](docs/media/beta-banner.webp)

KuroPet 是基于 [KuroCat](https://github.com/qianyiai/KuroCat) 二次开发的桌宠。内置奶油泰迪、白色西高地和原版猫咪、大肥鱼。应用标识、配置和 MCP 端口独立，支持与原版并存。

![应用渲染器中两只狗使用短爪打字、歪头、摇尾和庆祝的实际动画](docs/media/pets-live.gif)

上方 GIF 由 KuroPet 桌面前端在 Chromium 中运行真实模型并接收脚本输入时录制。[Apple Silicon 原生画布截图](docs/media/native-preview.webp)可单独查看。验证范围见 [测试报告](docs/功能测试报告.md)。

## 下载与安装

打开 [Beta 发布页](https://github.com/363006242/KuroPet/releases/tag/v0.9.0-beta)，选择对应安装包并用 `SHA256SUMS` 核对。

| 系统 | 文件 | 签名状态 |
| --- | --- | --- |
| Windows x64 | `KuroPet-windows-x64-setup.exe` | 无 Authenticode 签名 |
| macOS Apple Silicon | `KuroPet-macos-arm64.dmg` | 临时签名，未公证 |
| macOS Intel | `KuroPet-macos-x64.dmg`（如发布页提供） | 临时签名，未公证 |

Windows 双击运行安装程序。macOS 打开磁盘映像，将 KuroPet 拖到应用程序目录。遇到系统或企业安全策略阻止时保留系统保护。启动后，通过托盘或右键菜单进入「角色外观 → 狗狗」。

## 用 AI 智能体一键部署

复制下面这段文字发送给 Codex、Claude Code、WorkBuddy、Google Antigravity、Cursor 或 Gemini CLI。

> 请从 https://github.com/363006242/KuroPet 安装并启动 KuroPet 0.9.0 Beta。阅读 AGENTS.md，识别操作系统和处理器，下载正确的发行包并校验 SHA-256。遇到未签名安装包、系统拦截、管理员权限或依赖安装时先征求我的同意，保留系统安全保护。验证运行状态并告诉我如何切换宠物，失败时运行诊断脚本并说明原因。

项目提供安装、更新、卸载和诊断脚本。发行包安装无需 Rust、Node.js、Python 或 Blender。Beta 的签名状态可能使自动安装按系统策略停止。[智能体部署指南](AGENTS.md)

## 功能与开发

- 狗狗采用可编辑的独立 Blender 工程，3D 模式提供蒙皮姿态，2D 模式使用从同一模型导出的视线和姿态图集。
- 支持呼吸眨眼、鼠标跟随、短爪键鼠互动、歪头、摇尾、摸头、吐舌、休息和庆祝，保留原版桌宠、智能体状态联动及 MCP。
- 可通过托盘选择高清、标准或低功耗；详细功能、性能和验证状态见 [测试报告](docs/功能测试报告.md) 和 [更新日志](CHANGELOG.md)。
- 欢迎通过 [Issues](https://github.com/363006242/KuroPet/issues) 反馈问题，或阅读 [贡献指南](CONTRIBUTING.md)、[宠物素材规范](docs/宠物素材规范.md)、[Blender 工程](art/pets/README.md) 与 [隐私说明](PRIVACY.md)。

KuroPet 使用 [MIT 许可](LICENSE)，保留 [qianyiai/KuroCat](https://github.com/qianyiai/KuroCat) 的版权声明。感谢 [KuroCat-Puppy](https://github.com/Kreston8/KuroCat-Puppy) 提供设计参考。[第三方素材与依赖](THIRD_PARTY_NOTICES.md)
