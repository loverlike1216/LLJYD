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

## D03-02 · 2026-12-12 · 实验复核

v1，来源为 Codex 对证据提交 33c4fc9 的[工程判断](../v1/reports/stage03/REVALIDATE_DECISION.md)。REVISE。不得据此冻结正式架构。保留 B 优先、A′、A 和其他回退。IN-01/02 暂不纳入默认。原始 003–011 仍按[问题索引](PLANNING_PROBLEMS.md)追溯。新增 [P-20261212-012](../AI-problem/problem/P-20261212-012__stage03-gate.md) 为 OPEN，UTF-8 LF SHA256 为 2f391c57229ec1a193cc64811bdceb289caa1d9352b643442324ade6d66b5617。没有伪造 ChatGPT 正式决策。

## D03-03 · 2026-12-12 · P-20261212-012 专项修订

[用户明确批准](../AI-problem/decision/P-20261212-012__stage03-gate.md)在 v1 Stage 03 范围继续。已以 SHA-256、版本和问题 ID 核对原文。覆盖前条的等待修订审批，保持 5 ns、精度、延迟、资源和全部失败判退条件。四槽 B 和同深度 A′、其余回退路径均保留。普通分支沿用 codex/stage03-feasibility，基点 a00cf59，不授权 Stage 04。

## D03-04 · 2026-12-13 · 专项修订证据复审

v1。依据 4da2668 的[复审表](../v1/reports/stage03/revision/REVALIDATE_DECISION.md)作出的 Codex 工程判断，未取得外部 ChatGPT 裁决。D03-03 范围内本轮已执行。D03-02 的时序判断保留在其对应提交。静态近旁路、分片乘与单步除、寄存读出四槽 B 和同深度 A′ 有新的 200 MHz 局部证据。保持 B 优先及全部判退，保留静态、单步、小表全刷、逐位与轮转对照。IN-01/02 仍撤出默认。单核集成与创新价值未核准。

六拍浮点两种策略均有多级负建立裕量。时序不接受，维持 REVISE。新增 [P-20261213-013](../AI-problem/problem/P-20261213-013__stage03-revision.md)，OPEN，UTF-8 LF SHA-256 为 `c8dbd63dfcfc735e24edcc2aba6ecd0b3942e21ce8b3f761eca2a9066b57143a`。需裁决下一轮联合改造与多端点验证范围。停止在 Stage 03。
