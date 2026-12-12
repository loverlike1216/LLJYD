# 已采纳的工程决定

| 日期 | 来源 | 决定及依据 |
|---|---|---|
| 2026-12-12 | 用户的工作区确认 | LLJYD 根目录使用 `E:\Codex_project\JYD`。Git 历史从 `loverlike1216/LLJYD` 的 `main` 初始提交建立，Stage 01 在 `stage01/environment-setup` 工作。 |
| 2026-12-12 | 用户授权以及 DISM 输出 | 启用 WSL 2 的两个 Windows 功能，先通知用户再安排重启。有效日志在 `v1/artifacts/environment/wsl-features.log`。 |
| 2026-12-12 | 工具兼容验证 | PowerShell 7 编排 Vivado 2025.2、项目内 Windows MSYS2 与 xPack。Verilator 显式使用 C++17，Spike 使用 GNU++23 和 MSYS 宿主适配。复现不依赖等待 WSL。 |
| 2026-12-12 | 工具验证范围 | 用 `xc7z020clg400-2` 验证现有 Vivado 流程。正式器件和平台接口以组委会资料为准。 |

## 2026-12-12 · 本轮执行边界

- D02-01 来自用户粘贴的 Stage 02 正式指令。v1 在合并后的 main 上新建 stage02/technical-planning，交付规划和交接后停止。该授权未涉及批准架构或启动实验。
- D02-02 来自用户 National-First 要求与 N07。单仓单核心，按阶段适配。国赛同 CPU、核内配置和依赖 IP，首选同一核验位流，例外须按赛事流程事先获准。
- D02-03 来自 0aef5d6 静态调查。旧 SP 两项仅有构建证据，正式验证需补逐层精度审计。无权修改算法、精度要求、统一数据或校验。
- [003–011 提案](PLANNING_PROBLEMS.md)均待评审。推荐 B 只指优先验证顺序，A′ 为受控基线。不得将暂定 part、地址、参数、性能和 Linux 样本升级为已批准事实。

## D03-01 · 2026-12-12 · 用户授权

用户批准了 Stage 02 规划和八项验证。对应 v1 [P-20261212-003 至 011 原问题摘要](PLANNING_PROBLEMS.md)，来源为[用户原文](../AI-interaction-memory/codex/stage03.md)。B 优先验证，A′ 同深度阻塞对照，所有失败回退条件保留。批准范围止于 Stage 03 实验、复核及交接。技术提案需依据实验重新审查，当前尚无正式冻结。没有外部 ChatGPT 决策回传。
