# 已采纳的工程决定

| 日期 | 来源 | 决定及依据 |
|---|---|---|
| 2026-12-12 | 用户的工作区确认 | LLJYD 根目录使用 `E:\Codex_project\JYD`。Git 历史从 `loverlike1216/LLJYD` 的 `main` 初始提交建立，Stage 01 在 `stage01/environment-setup` 工作。 |
| 2026-12-12 | 用户授权以及 DISM 输出 | 启用 WSL 2 的两个 Windows 功能，先通知用户再安排重启。有效日志在 `v1/artifacts/environment/wsl-features.log`。 |
| 2026-12-12 | 工具兼容验证 | PowerShell 7 编排 Vivado 2025.2、项目内 Windows MSYS2 与 xPack。Verilator 显式使用 C++17，Spike 使用 GNU++23 和 MSYS 宿主适配。复现不依赖等待 WSL。 |
| 2026-12-12 | 工具验证范围 | 用 `xc7z020clg400-2` 验证现有 Vivado 流程。正式器件和平台接口以组委会资料为准。 |
