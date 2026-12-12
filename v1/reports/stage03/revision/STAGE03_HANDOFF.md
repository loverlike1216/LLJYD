# LLJYD v1 · Stage 03 专项修订交接

**REVISE，停在 Stage 03。** 2026-12-13，用户授权的八项原型专项修订已完成本轮实验。发射近旁路、分片乘与单步除、四槽 B 和同深度 A′ 已取得 200 MHz 双策略局部时序证据。完整六拍浮点仍失败，系统精确提交及目标平台验证仍有缺口。Stage 04、正式架构冻结、上板、合并和版本变更均待用户批准。

## 身份与恢复

- 工作区 E:/Codex_project/JYD，仓库 [loverlike1216/LLJYD](https://github.com/loverlike1216/LLJYD)，分支 codex/stage03-feasibility。草稿 [PR #3](https://github.com/loverlike1216/LLJYD/pull/3) 的基线是 stage02/technical-planning 的 c278e4a。首轮交接 a00cf59，本轮源 f386c3d、143a31b。证据提交见[当前检查点](../../../../shared/CONTEXT_CHECKPOINT.md)，状态提交查 Git 日志。
- 先读 [P-012 用户裁决](../../../../AI-problem/decision/P-20261212-012__stage03-gate.md)、[执行约定](../../../experiments/stage03/EXECUTION.md)、[原始合同](../../../docs/planning/STAGE03_POC_PLAN.md)、[逐问题复审](REVALIDATE_DECISION.md) 和 [P-013](../../../../AI-problem/problem/P-20261213-013__stage03-revision.md)。同核、统一配置、原始输入、一次舍入、非正规数、零错误和全部失败回退条件持续有效。外部 ChatGPT 历史和独立审查结论未取得。
- 实验源在 v1/experiments/stage03，原始文件在 v1/artifacts/stage03/r1。公开仓库只含自主实现、脱敏证据与索引。保留原始比赛资料、波形、DCP、第三方软件、失败批次和用户原有未跟踪图片。恢复前核实 origin、分支、工作树、v1 和最新报告。

## 实测决策表

Vivado 2025.2，xc7z020clg400-2，OOC 双策略。下表 WNS 为 5 ns 下同一配置的较差值。功能测试和物理筛查各自判定。实际目标器件 H 及台架仍待核实。

|实验|观测值|本轮处置|
|---|---|---|
|01 发射|静态近旁路 +0.115 ns，热 ALU 与 RAW 均约 0.99989 IPC，误判到下一有效 X 最长 5 拍|局部通过。动态预测两个主变体未过 5 ns，保留静态、简化与 A 回退|
|02 整数 M8|分片单步 +0.118 ns，4 DSP，乘法 L3、II1，除法 L34|局部通过。退出快路默认，保留已测单步|
|03 浮点|完整六拍首轮 −9.769 ns，本轮主实现 −2.295 ns，分组并行 −1.418 ns。除/根 29/30 拍，转换 3 拍。两套布线网表各过 1,448 笔功能复查|时序阻塞。舍入、对阶、乘积与解包需联合复核。九拍同时超延迟和时序两门|
|04 提交|寄存读出版本 B +0.196 ns、A′ +0.048 ns。三组时间比 1、0.866670、0.613644，几何均值 0.810196|相对门和局部 200 MHz 均过。保留四槽优先、A′、二槽、A 以及完整判退。缩槽当前不达相对时间门，八槽违例|
|05 缓存|双路 32 B +0.433 ns，210 MHz +0.195 ns。混合组相对直映 miss 减少 53.39%，时间减少 47.71%|保留条件候选。直映也通过 200 MHz，写回失败，真实外存和 I/D 联动未验证|
|06 特权|4/8 项 TLB +0.310/+0.029 ns，权限、旧页重试和原子参考通过受控测试|保留小表全刷。真实物理 PTW、共享锁、跨页和精确异常待证|
|07 创新|跳位 B4 相对 B0 等频除根和混合耗时下降 11.98%、6.04%，210 MHz 差 2.500 ns。头优先按配对时钟慢 2.02%|两项撤出默认，保留逐位、展开和轮转对照。创新等级待审|
|08 平台|最差 +0.576 ns、保持 +0.082 ns。三种时钟比，CDC Critical 0。九项 ELF 共 61 窗读回|保留协议实验。CDC 警告、真实外存和整程序执行待验。九项均超过单个 64 KiB 窗口|

## 复核证据

[仿真与 V01–V13](SIMULATION_REPORT.md) · [主表](SUMMARY.csv) · [主配置变化](CHANGE.csv) · [配对](PAIRS.csv) · [四槽对照](DRAIN_PAIRS.csv) · [浮点端点](FPU_PATHS.csv) · [反例及恢复](FAILURES.md) · [重放说明](../../../experiments/stage03/README.md)

主回归 180 次，逐笔应答 163,274,034 次，28 组 XSIM 和 28 个预期失败。补充回放 141 次，含重复测试集。浮点和提交存在过真实失败，已保留日志、错误样本和修订复测结果。合计 59 种物理配置，运行 Default 与 Explore。每个批次的两条策略使用同一优化网表。不同批次的最佳时序与拍数不能互换。全部为板外独立原型，正式 DUT、Linux、板上运行、官方分数和独立评审均未完成。

在根目录以 PowerShell 7 执行。

~~~powershell
. ./v1/scripts/activate.ps1
& "$env:LLJYD_LOCAL/venv/Scripts/python.exe" -B v1/experiments/stage03/check_reports.py --local
if ($LASTEXITCODE) { throw 'Stage 03 evidence mismatch' }
~~~

仅有 Git 文件时用普通 Python 运行同一脚本并省略 --local，核对公开表。全量重跑入口 replay.ps1 要求完整 Stage 01 依赖和空的 r1，现有运行目录受保护。原始失败批次保留本机。单机分组复验通过，跨电脑整轮尚未验证。

## 停止位置

先审 P-013 的联合重构范围和验证边界。下一次修订需用户确定方向，继续按全部原始门槛核对两个仿真器、参考模型、真实主路径和两种布局布线。系统层仍须把多端点迟返、权限、异常、存储副作用、CDC 及九项真实负载放在同一配置下验证。当前停止，等待用户裁决。
