# LLJYD

第十一届全国大学生集成电路创新创业大赛竞业达杯，RISC-V CPU 设计与系统性能测评。

- [v1 Stage 01 环境报告](v1/reports/environment/ENVIRONMENT_REPORT.md)
- [环境复现](v1/reports/environment/ENVIRONMENT_REPRODUCTION.md)
- [Stage 01 交接](v1/reports/environment/STAGE01_HANDOFF.md)
- [当前检查点](shared/CONTEXT_CHECKPOINT.md)

## v1 · Stage 02 技术规划

[交接与文档导航](v1/reports/planning/STAGE02_HANDOFF.md) · [独立审查摘要](v1/reports/planning/STAGE02_REVIEW_SUMMARY.md) · [八项原型计划](v1/docs/planning/STAGE03_POC_PLAN.md) · [待评审问题](shared/PLANNING_PROBLEMS.md)

规划建议 ACCEPT WITH LIMITATIONS，路线 PENDING_POC。该阶段的实验启动等待已由用户批准解除。

## v1 Stage 03 · 首轮归档

[八项实验交接](v1/reports/stage03/STAGE03_HANDOFF.md) · [仿真与实现](v1/reports/stage03/SIMULATION_REPORT.md) · [量化表](v1/reports/stage03/SUMMARY.csv) · [复现](v1/experiments/stage03/README.md)

门禁 REVISE。B 保留为优先验证方案，A′ 与其他回退不变。独立路径有时序失败，未经批准不得进入 Stage 04。

## v1 Stage 03 · 专项修订后停止 · 2026-12-13

**REVISE**。在 xc7z020clg400-2 独立实验中，发射静态近旁路、分片乘与单步除、四槽 B 和 A′ 通过两种布局布线策略的 5 ns 检查。六拍浮点最差 WNS 为 −1.418 ns，仍阻塞架构冻结。未获 Stage 04 授权。

[修订交接](v1/reports/stage03/revision/STAGE03_HANDOFF.md) · [仿真与实现](v1/reports/stage03/revision/SIMULATION_REPORT.md) · [决策复审](v1/reports/stage03/revision/REVALIDATE_DECISION.md) · [P-013](AI-problem/problem/P-20261213-013__stage03-revision.md) · [当前检查点](shared/CONTEXT_CHECKPOINT.md)
