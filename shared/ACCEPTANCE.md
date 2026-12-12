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
