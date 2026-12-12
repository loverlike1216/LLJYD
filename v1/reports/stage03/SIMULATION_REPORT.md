# LLJYD v1 · Stage 03 仿真与实现报告

**结果 PARTIAL，门禁 REVISE。** 2026-12-12，Codex 本机执行。仓库 loverlike1216/LLJYD，分支 codex/stage03-feasibility。0ef2b9e 为首批实验归档，a400d23 为块 RAM 修复和复核源。目录 `E:\Codex_project\JYD`。本报告与 [Stage 03 合同](../../docs/planning/STAGE03_POC_PLAN.md)、[架构复审](REVALIDATE_DECISION.md)、[交接](STAGE03_HANDOFF.md)配套。

## 可复查的执行范围

本机 PowerShell 7.6.9、Python 3.10.11、MSYS2 UCRT g++ 16.2.0、Verilator 5.054、Vivado/XSIM 2025.2 Build 6299465、xPack GCC 15.2.0、Spike、Berkeley SoftFloat 与 TestFloat。来源见 [锁](../../env/TOOLCHAIN_LOCK.json)及[许可记录](../environment/THIRD_PARTY_LICENSES.md)。实际 OOC 运行证明本机工具范围，不能外推许可或板级支持。工具输入输出保存在 `v1/artifacts/stage03`。原始路径不对外发布。

1. [仿真入口](../../experiments/stage03/run.py)为每个变体生成二进制期望、前 256 笔抽样和输入摘要。Verilator 开启断言，C++17 驱动对每笔正常和随机反压应答检查值与次序，监测停顿、未返回和多返回。4096 拍无进展为失败。固定组内不主动插入输入空泡，混合相关链等待退休。02/03/04/07 额外在不同进度处 kill 12 次，监视取消后的静默窗口。主 seed 十进制 20301–20308，回归分别 +1、+2。
2. 28 个主仿真变体，主种子含 28 组 XSIM 独立内核重放，均为同一批参考样本，每变体一次 256 笔。28 组首笔翻位均捕获 MISMATCH 和 exit 3。XSIM 逐条发送，不覆盖全部高并发压力。Verilator 测试退出 0，lint 使用非致命警告选项，结果按断言和数据核对。另有单独的反端序和不可见旧代返回检查。
3. 主回归 180 次正常或压力回放，累计 163,274,034 次应答，包含相同输入跨变体、时钟和反压的重复。单列 TestFloat 31,747,632 笔、Spike M8 和原子、附加触发器、写回、映射变更、串口、整数阈值等，未重复算进主数。参考程序和多仿真器提供交叉证据。没有人工评审通过或完整独立 CPU 模型认证。
4. [物理总表](SUMMARY.csv)共 32 个变体 × 2 种策略，含 03 的 4 个物理限操作配置。按时钟和层次分别统计，共享 DCP 的变体不作为独立布局样本。实现命令为 `vivado -mode batch -source route.tcl` 或 `bank.tcl`，均为 Z=xc7z020clg400-2、统一寄存壳、5 ns 主时钟。单独策略 Default 和 Explore 用同一优化网表，02 的 Explore 追加 phys_opt_design。无伪多周期。08 主外设双时钟采用 datapath-only 最大延迟与 Gray 总线偏斜约束。变体并列运行的时钟与端口独立，物理资源共享会影响布线，绝不能相加当整核。
5. 主批次按 01–08 分别为 impl1、impl2、bank1、bank2、bank2、bank1、bank1、impl2。主布线批次进程退出 0、route_errors=0、内部无未约束端点。时序按两种策略的各列最差值独立取，资源取峰值。表格中空 met_ns 表示未测得满足两策略所有 setup、hold 和脉宽要求的点。取原 DCP 后改时钟重算 STA，未对每个周期重新布局。目标频率按原合同另列。WARNING 35-197/198 涉及无固定时钟位置或分区引脚，边界时延和偏斜仍须在真实壳中复测。保留所有负值。ZPS7-1、RTSTAT-10 属筛查壳限制，DSP 相关 DPIP、DPOP 告警留作拆级依据。
6. [时间配对](PAIRS.csv)同时给出 T 比和周期比，T=cycles×两策略都满足的最短已测周期。任一方没有满足点时留空。仅是离散后布局预算。04 用 refine2 加扫 5.25–6.25 ns。默认组间排空、状态延续，每组从首个发起到末应答，含灌入和排空。所有 IPC、等频改进、STA 预算均不得解释为赛题得分或真实板频。

## 证据索引

每个 poc-NN 目录有 README、runs.csv、results.csv、latency.csv、evidence.csv、physical.csv、sweep.csv、paths.csv 和 implementation_hashes.csv。主 seed 无背压延迟给出 L 分布，连续流可由 last_accept/(n−1) 复核平均 II。事件为 diag 低 8 位在应答时逐位累计，不能把采样计数直接当所有时钟的停顿原因。mode 三字段依次为反压开关、CPU 半周期、外设半周期。XSIM 使用独立的 5/8 半周期。PC、GPR/FPR、握手与迭代 Q/R 的详细信号可从短波形复查。协议样本和哈希可见下表。

|实验|主回归应答数|关键证据|
|---|---:|---|
|[01](poc-01/README.md)|7,870,464|[三组指定路径](poc-01/critical.csv)|
|[02](poc-02/README.md)|23,302,656|[延迟直方图](poc-02/latency.csv)|
|[03](poc-03/README.md)|39,861,696|[向量](poc-03/testfloat.csv)和[慢模型](poc-03/slow.csv)|
|[04](poc-04/README.md)|18,009,216|[额外时钟扫描](poc-04/refine.csv)|
|[05](poc-05/README.md)|62,920,704|[激励相同证明](poc-05/stimulus.csv)|
|[06](poc-06/README.md)|1,070,016|[权限与原子](poc-06/results.csv)|
|[07](poc-07/README.md)|7,455,744|[消融](poc-07/results.csv)和[整数边界](poc-07/bounds.json)|
|[08](poc-08/README.md)|2,783,538|[九项 ELF](poc-08/software.csv)和[CDC](poc-08/physical.csv)|

[追加实现](EXTRA_PHYSICAL.csv)含 FPU 切分、04 guard 和 05 wb。[其他哈希](EXTRA_HASHES.csv)定位本地辅助实验和工具输出。首版 05 合成容量超限、08 CDC 严重告警、03 转换错误、01 参考错误、07 断言优先级和 SC 首次失败均保留原始批次。05 修正后三种子、四变体的向量摘要、无反压和反压完整逐组日志与首版逐字节一致。前后证据不得互换。

## V01 至 V13 覆盖边界

|项|证据|缺口|
|---|---|---|
|V01|01/02 受控 ALU、M8 与 PC|完整译码、取错路径与所有指令组合|
|V02|03/07 算术、转换、比较和五标志|全部 26 条 F、访存和 CSR 集成|
|V03|04 顺序标记、06 前态和返回|FS Off、只读 CSR、异常碰撞|
|V04|三种槽深及阻塞对照与额外 guard|真实多 FU 迟返与连续回绕，真实抢占|
|V05|05 字节模型、单请求、错误与 FENCE.I|多主、逐拍错误、I/D 一致性和真实总线|
|V06|06 权限矩阵、比较重试、Spike 原子|完整物理 PTW、跨页取指和真实 SMP|
|V07|Spike 检查程序和独立 RTL 队列|正式退休 trace PENDING_DUT|
|V08|Stage 01 依赖记录|ACT4/Sail BLOCKED，DUT 待接入|
|V09|08 本地协议和参考 BSP 交叉构建|MSH、任务隔离、GPIO、真实定时|
|V10|九项静态精度、ABI、栈帧、库和装载区审计|未在 Nano 下跑统一迭代、原校验或计时|
|V11|32 变体双策略布线完成|核心时序 FAIL，H 未知|
|V12–V13|DEFERRED|官方封包、目标板和同一位流 Linux 需另行授权与实物|

## 复核

依[实验说明](../../experiments/stage03/README.md)设置环境。公开检出运行 `python -B v1/experiments/stage03/check_reports.py`，核对覆盖、算术和配对。保存原始结果的机器还可加 `--local` 验证 1,211 条哈希。`collect.py --verify` 另核命令退出、输入与源码，`compare.py` 重算成对结果，`audit_extra.py --verify` 核辅助实验。生成的历史报告对应本次目录名。整批重放入口保护已有结果。每组命令在本轮分别真实执行，未在第二台主机全量复跑。
