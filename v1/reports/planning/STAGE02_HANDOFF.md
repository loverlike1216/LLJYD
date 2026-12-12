# LLJYD v1 · Stage 02 交接给可行性验证

**规划验收建议 ACCEPT WITH LIMITATIONS。技术路线 PENDING_POC。Stage 03 未启动。** 用户需先决定是否接受规划并授权独立原型。所有性能和面积都是假设或目标。未编写正式 RTL，未做 CPU 仿真、布局布线、板测或 Linux 启动。

## 恢复基线

- 正式根 `E:\Codex_project\JYD`，仓库 [loverlike1216/LLJYD](https://github.com/loverlike1216/LLJYD)。PR #1 已合并，Stage 02 从 main `6b1ae90981f220f2da13f81524342e9effc284df` 开发，分支 `stage02/technical-planning`。研究与静态探针 `0aef5d6`，主体方案及问题 `1e66cb771f4aba9af9d14cba52a7f8491e3d4f6b`。文档状态提交另用 git log 核对，不把历史验证 b148bf8 当当前 HEAD。
- 先查 [guide](../../../guide.md)、[项目状态](../../../shared/PROJECT_STATE.json)、[版本](../../../shared/VERSION_STATE.json)、[检查点](../../../shared/CONTEXT_CHECKPOINT.md)、[计划](../../../shared/CURRENT_PLAN.md)、[问题及哈希](../../../shared/PLANNING_PROBLEMS.md)。若 main 尚未合入，要从实际开发分支读取。保留原用户文件和忽略目录，禁止通过清理恢复。
- 复核命令为在 v1/artifacts/planning 下执行 `pwsh -NoProfile -File ../../scripts/check_env.ps1`，记录包装器状态。回到根目录，用 `v1/env/.local/venv/Scripts/python.exe -B v1/scripts/planning/check.py --local` 验证当前记录和历史哈希。其他电脑无历史产物可去掉 --local。此检查不启动任何 DUT。工具缺失才参照[环境复现](../environment/ENVIRONMENT_REPRODUCTION.md)，不要盲目升级或覆盖。

## 设计输入和推荐

[赛题矩阵](../../docs/planning/REQUIREMENTS_TRACEABILITY_MATRIX.md) 和[调研](../../docs/planning/TECHNOLOGY_RESEARCH.md)为输入。初赛 45 指令/59 点，分区硬 F、CSR、异常/119 点，两次官方模拟后本地同模板 bit 远测。总决赛在同核上用 Nano 3.1.5 执行 CoreMark-Pro v1.1.2743 九项，每项 -c1 -w1，九项全有效方能排名。Linux 作为同核同配置同 IP、默认同 bit 的附加题。正式资源未知时只验证本地可配置假设。

推荐[路线 B](../../docs/planning/ARCHITECTURE_TRADEOFF.md)与[单源配置](../../docs/planning/COMPETITION_PROFILES.md)。七段标量主路径、4 槽、单写者、独立长操作可重叠、单退休、设备访问与 Store 队首授权。阻塞 A′ 做同构对照。排除未经证实的双发射收益。按[系统](../../docs/planning/SYSTEM_ARCHITECTURE.md)、[CPU](../../docs/planning/CPU_MICROARCHITECTURE.md)、[接口](../../docs/planning/INTERFACE_SPECIFICATION.md)核对冲刷代际和时序。按[算术](../../docs/planning/FPU_ARCHITECTURE.md)核对全积、借位、GRS、异常和迭代。按[存储](../../docs/planning/MEMORY_SUBSYSTEM.md)与[Linux 能力](../../docs/planning/LINUX_READINESS.md)核对翻译、PTW 一致性和原子。

## 实测与不能跳过的核实

[基线审计](BASELINE_AUDIT.md)记录 18 项哈希、官网快照、WSL 和 HLS 工程。Windows PowerShell 7 + 项目内 MSYS2、xPack、Python、Verilator 5.054/C++17、Spike、SoftFloat/TestFloat 和原生 Vivado/XSIM 2025.2 为候选工具组合。重启后 WSL 运行包未就绪，Sail 与 DUT 未齐。ACT4 不得用 Spike 日志代替。Vitis HLS C 仿真通过，嵌入式项目未验证。官方器件、XDC、存储拓扑、详细接入、COE、Linux 规则均待核。

[静态调查](WORKLOAD_ANALYSIS.md)发现内层 SP 编译缺精度宏并在独立目录复核，不能使用旧 SP 产物做负载特征依据。两个 DP 负载依赖软件双精度，radix2 现有静态段已超过 Z 全部片上 BRAM。先取得实际外存预算。无运行时间和正确性分数。[创新](../../docs/planning/INNOVATION_ANALYSIS.md)的连续零位推进只取得整数数学预筛证据。

## 仅在获批后

1. 再核 [外部依赖](../../../shared/BLOCKERS.md) 和 P-003–011 的 ID、哈希与授权。先锁实验 manifest、seed、参考、报错和证据路径。官方资料不齐时不能标称正式目标。
2. 按 [POC 合同](../../docs/planning/STAGE03_POC_PLAN.md)开展 01 关键路径、02 整数、03 浮点、05 存储、06 特权原子。04 用 01 接口检验精确退休，07 用 03/04 做消融，08 核平台和精度。目录限 v1/experiments/stage03，严禁写入正式产品区。
3. 用[指标](../../docs/planning/PERFORMANCE_TARGETS.md)与[验证矩阵](../../docs/planning/VERIFICATION_PLAN.md)对每个候选给出真实证据。失败按[风险表](../../docs/planning/RISK_REGISTER.md)回退并重测，逐项 REVALIDATE_DECISION。用户复核前不能按[开发路线](../../docs/planning/DEVELOPMENT_ROADMAP.md)开始 Stage 04。

## 同步记录

主体交接提交 775236c 已在 [草稿 PR #2](https://github.com/loverlike1216/LLJYD/pull/2) 确认，目标 main，未自动合并。状态跟踪提交随同一 PR 更新。离线交接可在 Git 导出目录用 Python 3.10 运行 `python -B v1/scripts/planning/check.py`。本机另跑 --local。两者分别核对规划材料和本机历史证据。八个可编辑图块经 Mermaid 11.12.2 解析通过，未进行图像渲染验收。
