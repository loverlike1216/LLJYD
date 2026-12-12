# LLJYD 对话恢复指南

来源范围为本次 Codex Stage 01 任务及本轮用户补充，状态 `PARTIAL`。正式工程状态见 [Checkpoint](shared/CONTEXT_CHECKPOINT.md)。

## 项目背景和有效要求

- LLJYD 参加第十一届全国大学生集成电路创新创业大赛竞业达杯，面向全国总决赛和国家级一等奖技术竞争力。项目目标为自主实现高性能 RV32 CPU、硬件单精度浮点和 SoC，兼顾后续 FPGA 验证与 Linux 移植。
- 用户确认实际工作区是 `E:\Codex_project\JYD`。任务最初的 `E:\Codex_project\LLJYD` 是候选路径。GitHub 公开仓库为 `loverlike1216/LLJYD`。
- 当前工程版本为 `v1`。本轮仅授权 Stage 01 环境搭建、验证和交接。Stage 02 技术路线规划须由用户明确发起，交接目标模型为 GPT-6.3 Astra，建议 Extra High。
- 本机优先复用合法 Vivado，Windows 以 PowerShell 7 统一编排。项目专属工具和下载必须留在批准路径内，不改全局 PATH。
- 本轮用户授权启用 WSL 2 系统组件，并要求在重启前通知。两个 DISM 调用均返回 3010，已单独通知用户。系统当前等待重启，Windows 便携工具链独立工作。
- 官方指定 RT-Thread Nano 3.1.5 和 CoreMark-Pro v1.1.2743。Benchmark 算法、数据和校验保留原样。公开资料与受限文件的来源、版本及保存位置见 [官方资源记录](v1/reports/environment/OFFICIAL_RESOURCES.md)。
- 正式 CPU、FPU、Cache、MMU、流水线、FPGA 平台接口和 Linux 启动方案仍待后续规划。Stage 01 测试代码全部归入 `verification/env_smoke`。

## 恢复入口

从 [Stage 01 交接](v1/reports/environment/STAGE01_HANDOFF.md) 和 [正式验收](shared/ACCEPTANCE.md) 恢复。实际 HEAD、工具覆盖和阻塞以 Git、验证记录及 [Checkpoint](shared/CONTEXT_CHECKPOINT.md) 为准。

## 2026-12-12 · Stage 02 授权与范围变更

用户以 Stage 02 正式任务替代上文的等待状态。继续 v1，从 PR #1 合并点 6b1ae90 在 stage02/technical-planning 开展规划。仅允许调研、环境复核、隔离的分析脚本、数学探针与文档交接。完成后停止。架构审批和启动 Stage 03 必须由用户决定。未经验证不得使用计数器的时序或参考软件结果推断正式 CPU 能力。

全国总决赛优先，三阶段一份核心 RTL，国赛 Linux 与九项评测同核、同配置、同 IP，默认同一位流。候选 210–250 MHz 只用于探索。官方台架未知，保留本机资料与原有未跟踪文件。精度传播问题和外存风险见 [静态分析](v1/reports/planning/WORKLOAD_ANALYSIS.md)，现有环境事实见 [本轮审计](v1/reports/planning/BASELINE_AUDIT.md)。当前对话来源为用户粘贴的执行合同，历史同步 PARTIAL。

### Stage 02 交接更新

工程审查入口为[交接报告](v1/reports/planning/STAGE02_HANDOFF.md)和[问题哈希](shared/PLANNING_PROBLEMS.md)。主体规划提交 1e66cb7，方案 B、FMA 精度、存储、Linux 与优化均未批准。下游须先复核实际用户指令和仓库状态。核心约束为冻结前证据优先、单一核心、同一国赛配置和独立消融。旧记录所述 WSL 等待重启已由本次重启后检测更新为运行包缺失。未获得外部完整聊天或已切换模型的可验证信息。

## 2026-12-12 · Stage 03 授权

用户批准 Stage 02 技术路线规划，B 优先实验，保留 A′ 阻塞基线和全部判退条件。按 [8 项合同](v1/docs/planning/STAGE03_POC_PLAN.md)执行，使用分支 codex/stage03-feasibility，基点 c278e4a，源码仅在 v1/experiments/stage03，输出隔离在 v1/artifacts/stage03。Stage 02 的等待启动记录已被本轮指令取代。没有正式架构冻结、Stage 04、上板或合并授权。

### Stage 03 复核与停止

2026-12-12，基于用户的继续指令完成原型实验，证据提交 33c4fc9，恢复入口为[交接](v1/reports/stage03/STAGE03_HANDOFF.md)、[检查点](shared/CONTEXT_CHECKPOINT.md)、[P-012](AI-problem/problem/P-20261212-012__stage03-gate.md)。四槽 B 有局部相对收益，核心时序失败，A′ 也未通过首关。保留所有回退条件。缓存数组推断和 CDC 命令隔离的修复不代表正式系统合格。REVISE，停止。后续开发、合并和 Stage 04 均需新授权。交互记录仍为 PARTIAL。

## Stage 03 专项修订授权 · 2026-12-12

[用户原文及 P-012 裁决](AI-problem/decision/P-20261212-012__stage03-gate.md)解除上轮停止约束，仅允许在 v1 原分支 a00cf59 基线上进行专项修订。优先 FPU、近旁路与 M8，保留四槽 B、A′、全部回退及原判据。修订记录与首轮隔离。完成后停止，Stage 04 仍未授权。
