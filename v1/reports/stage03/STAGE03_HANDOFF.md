# LLJYD v1 · Stage 03 交接

**REVISE。停在 Stage 03，不进入 Stage 04。** 2026-12-12，工程根 `E:\Codex_project\JYD`，仓库 [loverlike1216/LLJYD](https://github.com/loverlike1216/LLJYD)，分支 `codex/stage03-feasibility`。以 Stage 02 的 c278e4a 为基点。[草稿 PR #3](https://github.com/loverlike1216/LLJYD/pull/3) 以尚未合并的 [PR #2](https://github.com/loverlike1216/LLJYD/pull/2) 为基线。源码归档 0ef2b9e，块 RAM 修复及补充实验 a400d23。交接检查点记录证据提交，后续状态提交以 Git 为准。

用户批准 Stage 02 规划，B 优先、A′ 同深度阻塞基线、全部回退条件保留。只授权独立实验。**八项原型均已实际进行 RTL 仿真、综合、布局和布线。** 已测结果不满足正式开发门禁。没有正式 CPU、整核性能、板级验证、Linux 启动、官方评测或独立评审通过声明。

## 应当保留的结论

|实验|本轮实测|处置|
|---|---|---|
|[01 发射](poc-01/README.md)|近旁路热流和紧邻依赖均 0.99989 IPC，V1 WNS −2.397 ns|FAIL。拆重定向、读源与停顿扇出，静态预测保留|
|[02 M8](poc-02/README.md)|乘 L3、II1，单步除 L34，快路 L2。四个变体均违例|FAIL。留单步对照，快路与展开不默认启用|
|[03 FPU](poc-03/README.md)|FMA L6、II1，除根 L27/28。合并 −9.769 ns。切分转换比较 −9.695 ns|FAIL。保持单舍入和非正规，转换、对阶和 round 拆级|
|[04 提交](poc-04/README.md)|四槽 B/A′ 等频周期比几何均值 0.768，离散时钟点时间比 0.735。两者最差 WNS −0.554/−0.778 ns|FAIL。保留 B 为实验优先、两槽、A′、A。八槽单组退化超限|
|[05 缓存](poc-05/README.md)|8 KiB 双路 32 B 在 5 ns 最差 +0.243 ns，4.7619 ns 仅 +0.005 ns。混合 miss 降 53.39%|局部时序与等频收益通过，整体 CONDITIONAL。直接映射保持失败，真实外存和 I/D 未验证|
|[06 特权](poc-06/README.md)|4/8 项 TLB 最差 −0.401/−1.173 ns，附加旧映射重读与 Spike 原子完成|FAIL。保留小表全刷，阻止 Linux 硬件冻结|
|[07 创新](poc-07/README.md)|合并跳位等频单元和混合省 12.42% 和 7.42%，不达 210 MHz|FAIL。撤回两项默认创新，留逐位与轮转|
|[08 平台](poc-08/README.md)|严重 CDC 208→0，保持 −0.019 ns。九项构建跨度 199,220–1,591,004 字节|FAIL。复核边界、CDC 告警和真实软件外存需求|

B 和 A′ 仅在 POC-04 的同壳、同负载下可配对。比较点为 5.625 ns 和 5.875 ns。不能把比值宣称为整核加速。任何单项的局部成功都不能替代 200 MHz 全部主路径验收。对照缺少合法闭合点时 [PAIRS](PAIRS.csv) 不填时间比。上文均以 Z 筛查，官方 H 到手必须按真实壳复测。

## 如何复核与恢复

1. 读 [guide](../../../guide.md)、[版本](../../../shared/VERSION_STATE.json)、[检查点](../../../shared/CONTEXT_CHECKPOINT.md)，对照当前分支、状态、实际 HEAD 与 origin。用户原有未跟踪图片、板卡资料和本地工具均需保留。
2. 看[验收报告及 V01–V13](SIMULATION_REPORT.md)、[双策略摘要](SUMMARY.csv)、[补充物理结果](EXTRA_PHYSICAL.csv)、[逐问题复审](REVALIDATE_DECISION.md)和[待决问题](../../../AI-problem/problem/P-20261212-012__stage03-gate.md)。每个实验的 runs、results、evidence、physical、paths、sweep 和哈希表可从子目录查到。短波形、命令与完整 DCP 位于同机 `v1/artifacts/stage03`，不随公开仓库分发。
3. 由 [实验入口](../../experiments/stage03/README.md)复核。PowerShell 7 根目录执行 `. ./v1/scripts/activate.ps1` 后，用 `& "$env:LLJYD_LOCAL/venv/Scripts/python.exe" -B v1/experiments/stage03/check_reports.py --local` 核对。三种子 28 个变体，主回放 163,274,034 次应答，28 组预期失败，28 组 XSIM 样本，另有 31,747,632 笔 TestFloat。全部运行与记录含义见报告。整合脚本尚未在第二台主机一次性跑通。
4. 后续首先应由用户审查证据与 [P-012](../../../AI-problem/problem/P-20261212-012__stage03-gate.md)。若另获 Stage 03 修订授权，先处理 FPU、发射和乘除关键路径，保留完整精度及零差异，再重测真实提交与取消、缓存、权限及协议边界。最后复测同一壳、两策略、原门槛、真实目标与板级约束。已保留的回退也要重跑。不得自动降频验收、启动 Stage 04、开 v2、合并或上板。

输入与限制分别见 [Stage 02 实验合同](../../docs/planning/STAGE03_POC_PLAN.md)与[本轮用户指令](../../../AI-interaction-memory/codex/stage03.md)。无可验证的模型切换或外部 ChatGPT 历史。接手者应以仓库和实际输出为准。
