---
checkpoint_id: CP-20261213-005
project_id: LLJYD
project_name: LLJYD
repository: https://github.com/loverlike1216/LLJYD.git
branch: codex/stage03-feasibility
base_commit: c278e4abc61c4db3797768c2866b70327610d5c4
head_commit: 4da26680264cfea97ce21d27dc5d067717454f67
active_version: v1
version_status: ACTIVE
current_stage: Stage 03 / FEASIBILITY
checkpoint_reason: End of Stage 03 revision under P-20261212-012
created_at: 2026-12-13T00:45:05+08:00
created_by: Codex
source_of_truth: repository
status: VALID
---

# LLJYD v1 · Stage 03 专项修订交接

**REVISE，停止。** 根目录 `E:\Codex_project\JYD`。head_commit 指写入检查点前的证据提交 4da2668。状态提交查 git log 和[草稿 PR #3](https://github.com/loverlike1216/LLJYD/pull/3)，目标 stage02/technical-planning。当前只维护 v1。用户要求面向国赛的自主单核、同配置与原始软件。未冻结正式架构。

## 决策与边界

[决策](DECISIONS.md)中的 D03-01 和 [D03-03 用户批准](../AI-problem/decision/P-20261212-012__stage03-gate.md)限定本轮。保留四槽 B 优先、同深度 A′、缩槽及 A 等全部回退，保持双策略 5 ns、210 MHz 探索、精度、单次舍入、延迟、吞吐、资源和零差异标准。禁止删反例、覆盖旧证据、擅自上板、发布、合并、升级或开启 Stage 04。保留本机原始资料和用户未跟踪图片。

## 已执行与变化

[CP-004](context-checkpoints/CP-20261212-004__v1__revision-progress.md)中待回收的实验已经结束。a00cf59 的首轮数据与本轮的 f386c3d、143a31b 分开保存。Verilator、XSIM、参考库、交叉工具、Vivado 2025.2 在 xc7z020clg400-2 完成受控仿真、综合及双策略 OOC 实现。07、08、cut3、queue 从原优化 DCP 补跑 Explore。主回归 163,274,034 次应答、28 组负例和 28 组 XSIM。59 个物理配置分批共用布局。本机核对 1,979 条哈希。详见[报告](../v1/reports/stage03/revision/SIMULATION_REPORT.md)、[反例](../v1/reports/stage03/revision/FAILURES.md)及[验收](ACCEPTANCE.md)。

D03-04 依据[复审](../v1/reports/stage03/revision/REVALIDATE_DECISION.md)更新对部分原型的判断。静态近旁路、整数 M8、四槽 B 与 A′ 的 5 ns 局部证据成立。B/A′ 配对时间几何均值 0.810196。六拍 FPU 两种策略 WNS −1.418/−1.402 ns，各 14/16 组端点违例。两份布线网表各通过 1,448 笔无 SDF 功能抽查。分离路径、加深流水或调度回退均未消除该阻塞。首轮失败与修订结果各自绑定对应配置，不能跨轮拼接。

## 风险和恢复

[未决问题](BLOCKERS.md)含原 001–011 及新 [P-013](../AI-problem/problem/P-20261213-013__stage03-revision.md)。多端点精确性、PTW、共享存储、CDC 和真实目标 H 尚待核实。九项 ELF 分窗读回不构成完整运行或计分。未完成板测、正式 DUT、Linux、跨机全量重放或独立审查。外部 ChatGPT 历史和模型切换状态不可核实。交互记录为 [PARTIAL](../AI-interaction-memory/INDEX.md)。

恢复时先读[指南](../guide.md)、[项目](PROJECT_STATE.json)、[版本](VERSION_STATE.json)、[计划](CURRENT_PLAN.md)及[修订交接](../v1/reports/stage03/revision/STAGE03_HANDOFF.md)。核对 Git、远端、版本和当前文件。原始输出 `v1/artifacts/stage03/r1` 保留，按[复现说明](../v1/experiments/stage03/README.md)执行 check_reports.py --local。下一步限审查 P-013，后续实施需明确授权。
