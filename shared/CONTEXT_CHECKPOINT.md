---
checkpoint_id: CP-20261212-001
project_id: LLJYD
project_name: LLJYD
repository: https://github.com/loverlike1216/LLJYD.git
branch: stage01/environment-setup
base_commit: 496f885460e3c044b5b9fdf1ab29a9d1b6f9cb8a
head_commit: b148bf86af4c0637af7cace1be92a7a0a29eeb67
active_version: v1
version_status: ACTIVE
current_stage: Stage 01 / ENVIRONMENT_SETUP
checkpoint_reason: Stage 01 environment handoff
created_at: 2026-12-12
created_by: Codex
source_of_truth: repository
status: VALID
---

# LLJYD v1 · 恢复检查点

## 身份与目标

工程根目录 `E:\Codex_project\JYD`，分支 `stage01/environment-setup`，GitHub 基线为 `main`。上方 HEAD 是验证的源码提交，保存报告的提交可从开发分支日志追溯。项目以第十一届集创赛竞业达杯总决赛为目标。当前交付范围为可复现的开发和验证工具链。

## 环境和已验证状态

Windows PowerShell 7、项目内 MSYS2/xPack 工具、Python venv 及原生 Vivado 组成当前工具环境。Verilator、RV32 编译、Spike、SoftFloat/TestFloat、文件转换、Vivado/XSIM、负例、参考软件和辅助工具的独立运行结果见 [验证记录](../v1/reports/environment/ENVIRONMENT_VALIDATION.md)。现有 RTL 是环境用计数器。CoreMark-Pro 与 RT-Thread 证据为交叉构建，实际 SoC 运行待后续阶段。

Stage 01 验收为 `ACCEPT WITH LIMITATIONS`。新的 PowerShell 进程在 `fresh-20261212-104450` 运行实际验收，七项核心测试及 SOFTWARE、TOOLS 全通过，进程退出码为 0。见 [运行清单及哈希](../v1/reports/environment/RUN_EVIDENCE.json)。

## 状态对账与正式决定

阶段目标、Git 身份及上游工具已核实。当前有效决定和来源见 [DECISIONS](DECISIONS.md) 与 [guide](../guide.md)。GitHub 上的 `main` 保留用户初始 README。Stage 01 分支承载本阶段工具和交接资料。模型切换为待用户发起；依据锁定源码提交、Git diff、文档索引和运行证据恢复。

## 阻塞与约束

- WSL 2 需重启和发行版验证。ACT4 待 Sail 0.17.1 参考宿主及 DUT 配置。正式台架和材料待组委会发放。参考问题见 [BLOCKERS](BLOCKERS.md)。
- Stage 01 用的候选 part、样例程序、参考 BSP 与位宽约束只作工具测试。正式项目未冻结 CPU、FPU、Cache、MMU、硬件和 Linux 路线。
- 能公开同步的范围限于工程脚本、状态和脱敏证据。已有 `AX7020` 板卡资料、专有文件和第三方本地缓存位于忽略路径。
- CoreMark-Pro 保持官方算法、输入和校验逻辑。下阶段不得将当前编译证据当作比赛成绩或上板结果。

## 下一步

等待用户启动 Stage 02。接手时先核对 [PROJECT_STATE](PROJECT_STATE.json)、[VERSION_STATE](VERSION_STATE.json)、本检查点、[CURRENT_PLAN](CURRENT_PLAN.md) 和本机最新证据。按 [交接](../v1/reports/environment/STAGE01_HANDOFF.md) 开始技术规划。
