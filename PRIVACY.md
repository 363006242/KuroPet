# 隐私说明 / Privacy

KuroPet 的桌面键鼠联动使用平台全局监听。键码在内存中短暂处理，用于本机 WebView 的虚拟按键高亮。它们不写入历史、应用日志或分析服务，OBS 和实时画面的键盘事件只传递通用脉冲。新安装默认关闭可选按键气泡。虚拟按键高亮和用户主动启用的气泡出现在屏幕上，屏幕共享或录制可能看到它们。检测到密码输入环境时会抑制按键细节。跨应用密码区域检测依赖操作系统和应用提供的信息。用户可以关闭键鼠联动或收回相应系统权限。

MCP HTTP、OBS 和智能体回调使用本机回环服务。设置、宠物定制和集成配置保存在本机。智能体联动可以显示客户端传来的任务摘要。客户端配置决定该摘要的内容。选择检查更新或运行安装脚本会访问对应的 GitHub 服务。

Desktop keyboard and mouse animation uses platform input hooks. Key codes are handled transiently for on-screen key highlights in the local WebView. They are excluded from history, app logs and telemetry. OBS and live-capture keyboard callbacks receive a generic pulse. Optional key bubbles are off by default for new profiles. Screen sharing and screen recorders can capture visible highlights and bubbles. Detected password fields suppress key details. Detection depends on what the operating system and the foreground application expose. Users can turn off input interactions or withdraw system permissions.

MCP HTTP, OBS and companion callbacks use loopback services. App settings, custom pets and integration configuration are stored locally. Companion status can display summaries provided by the client according to its own configuration. Update checks and installation scripts can connect to GitHub.
