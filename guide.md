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
