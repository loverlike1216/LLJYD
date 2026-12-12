# LLJYD v1 · Stage 01 验收

验收范围为本机工具链的真实可用性。目标是支撑 Stage 02 规划，并为后续实施留存可复现环境。

2026-12-12 最终判定为 `ACCEPT WITH LIMITATIONS`。全部核心环境项和新终端复跑通过。限制详见下方阻塞，Stage 02 可由用户启动。

| 验收条件 | 判据及证据入口 |
|---|---|
| 项目身份一致 | 已核对用户确认的工作区、远端、当前开发分支及起始 HEAD。 |
| RTL 与工具链 | Verilator、XSIM、Vivado 使用自编最小设计，实际编译、运行以及报告见 ENV-001、ENV-006。 |
| RV32 编译与 Spike | 实际 ELF32、软/硬浮点 ABI、ISA 属性、指令汇编及运行日志见 ENV-002、ENV-003。 |
| 浮点参考 | 定向向量和 TestFloat 参考核对见 ENV-004。 |
| 程序文件 | 实际格式读回、地址/端序核对、独立工具比对及无效 ELF 负例见 ENV-005。 |
| 自动化 | ENV-007 的两类故障产生预期非零退出码与 marker。ENV-008 用新的 PowerShell 7 进程重新执行。 |
| 上游软件 | Nano 3.1.5 GD32VF103 参考 BSP 及九个 CoreMark-Pro v1.1.2743 裸机 ELF 位于 SOFTWARE。|
| 可追溯 | [版本锁](../v1/env/TOOLCHAIN_LOCK.json)、[原始证据索引](../v1/reports/environment/ENVIRONMENT_VALIDATION.md)、[复现指南](../v1/reports/environment/ENVIRONMENT_REPRODUCTION.md)。 |

WSL、Sail、赛题平台及 DUT 级验收等未完成条件详见 [阻塞](BLOCKERS.md)。这些依赖允许 Stage 02 做条件化技术规划，后续约束以官方和实际验证为准。

## v1 · Stage 02 规划验收

Codex 建议 ACCEPT WITH LIMITATIONS，技术路线 PENDING_POC。用户审批和独立审查尚未完成。对照 [18 项交付导航](../v1/reports/planning/STAGE02_HANDOFF.md)和[独立审查包](../v1/reports/planning/STAGE02_REVIEW_SUMMARY.md)。

- 规则及统一性有章节定位、计分分段、未知与冲突台账。明确 profile、同核与提交证明。
- 比较 A/B/C，列出时钟与 CPI 的反转情景、硬件及接口预算、浮点位宽、翻译和异常边界。Linux 软 ABI 为待核路线。
- 9 项静态分析和两次隔离 SP 构建、11 个分数算例及零位机会统计提供规划依据。候选创新按时间、面积和独立消融判退。
- 13 组验证、8 项实验合同、回退和 Stage 04 模块依赖已列出。图源已解析，记录与本机哈希可用 check.py --local 复核。
- 无正式核、时序实测、赛题签名、操作系统运行或板级性能证据。外部平台与软件链缺口见 [BLOCKERS](BLOCKERS.md)。用户须另行允许 Stage 03。

## 2026-12-12 · v1 Stage 03 首轮门禁

**REVISE**。用户已批准 Stage 02 规划及实验，上一节的启动等待已结束。八项独立原型完成受控仿真和筛查，主统计覆盖 28 个仿真变体、32 个物理变体、双策略。确认主回归 163,274,034 次应答、28 个负例、28 组 XSIM、额外 TestFloat、Spike 和 1,211 条本机哈希。证据提交 33c4fc9。详见[报告](../v1/reports/stage03/SIMULATION_REPORT.md)。

四槽 B 负载收益符合相对条件，绝对时序不合格。核内多个单元、系统精确性、实际器件和软件尚有阻塞。A′ 并未通过 200 MHz。没有构成完整合格回退，不准自动进入 Stage 04。原门槛和同核要求不变。

## 2026-12-13 · v1 Stage 03 专项修订门禁

**REVISE**。4da2668 的[验证报告](../v1/reports/stage03/revision/SIMULATION_REPORT.md)和[失败记录](../v1/reports/stage03/revision/FAILURES.md)对应本轮。180 次主运行、163,274,034 次应答、28 组 XSIM 和 28 个输出翻转反例。补充回放 141 条共 261,106,512 次应答，包含重复输入。两份浮点布线网表各过 1,448 笔无 SDF 功能复核。本机 1,979 条哈希复查相符。

- xc7z020clg400-2 OOC 共 59 个物理配置，分批共享布局，按 Default、Explore 较差结果判定。主表 32 个中 10 个满足 5 ns 数值门。静态近旁路 +0.115 ns、M8 +0.118 ns。两者 210 MHz 仍未过。
- [四槽 B 与 A′](../v1/reports/stage03/revision/DRAIN_PAIRS.csv)在同批 5 ns 下 WNS 分别为 +0.196/+0.048 ns。三组时间比几何均值 0.810196，最差 1.000000，达到 ≤0.95 与 ≤1.05 的原型门。二槽相对门及八槽时序不通过。所有回退继续保留。
- [完整六拍浮点](../v1/reports/stage03/revision/PARALLEL_PHYSICAL.csv)时序失败。九拍不满足延迟限制，分离路径无法替代完整路径。整核、H、板测与正式软件没有获得通过证据。不得进入 Stage 04。
