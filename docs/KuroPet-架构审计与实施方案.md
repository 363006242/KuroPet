# KuroPet 架构审计与实施方案

- [KuroCat 上游基线 `8aaf8d45ccbfd3127971415a0691b4a7666cebec`](https://github.com/qianyiai/KuroCat/tree/8aaf8d45ccbfd3127971415a0691b4a7666cebec)
- [KuroCat-Puppy 参考基线 `cd0905d8e68a5d64a3e5fabd273ab56759b9bed5`](https://github.com/Kreston8/KuroCat-Puppy/tree/cd0905d8e68a5d64a3e5fabd273ab56759b9bed5)

| 模块 | 审计结果 | 实施 |
| --- | --- | --- |
| 桌面外壳和输入 | Tauri 2 与 Rust 管理透明窗口、托盘、单实例及系统级键鼠。不同平台使用各自输入和窗口实现 | 保留现有入口和权限逻辑，分离进程名、标识、配置目录、开机启动、服务端口和插件命名 |
| 渲染与动作 | `catEngine.ts` 在 Canvas 2D 上逐帧绘制，`catEngine3d.ts` 使用 Three.js 的连续身体、骨架挂点和着色器。两条管线各有睡眠、弹簧、视线、眨眼、打字和外设状态 | 新增犬种轮廓与几何层，继续使用原版时钟、节流、手势分发、前爪、外设和各模式窗口 |
| 皮肤 | Rust `cats.rs` 管理内置和 JSON 自定义皮肤，`catSkins.ts` 提供前端类型和默认配置 | 单一犬种数据源，既有皮肤字段和 ID 继续解析。犬种几何和外观覆写分开 |
| 角色与附加功能 | 大肥鱼使用独立 2D 精灵；换班剧情通过有限的原版角色素材实现；投喂、钓鱼和 OBS/直播各自接入宿主状态 | 保留角色和附加模块，犬种沿用通用交互，原版换班素材由现有白名单控制 |
| MCP 和 AI | Rust `mcp.rs` 提供 stdio、环回 HTTP，及 AI hook 入站事件。设置和皮肤变更通过主窗口与 OBS 推送 | 扩展物种识别、切换和犬种外观模板，继续使用现有 MCP 装载和校验 |
| 参考项目 | Windows 的 Win32 / GDI+ 用 13 张嵌入式 PNG，方向迟滞、脚底地标对齐、前一帧 170ms 淡出；同仓 Mac/Linux 路径仍是旧猫渲染 | 参考脚底坐标一致性和动作优先级。新素材使用两条跨平台可动几何管线 |
| 打包与许可 | 上游发布流程分别构建 Windows NSIS、macOS 通用 App、Linux 包，上游更新源、签名凭证与发布仓库绑定 | 使用独立的 macOS ARM64 和 Windows x64 构建入口。原许可和资源版权文件随源码保留 |

先制作并用生产渲染入口验证柴犬、柯基的两套模型与核心动作。通过首批测试后再加入其他犬种，随后测试素材导入、AI 联动、构建产物及平台特有行为。
