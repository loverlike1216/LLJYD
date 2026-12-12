# LLJYD v1 Stage 03 专项修订 · 仿真与物理验证

2026-12-12 至 13 日，Codex。仓库 [loverlike1216/LLJYD](https://github.com/loverlike1216/LLJYD)，分支 codex/stage03-feasibility，修订基点 a00cf59，主体 RTL 提交 f386c3d，补充实验和审计入口 143a31b。工作区 E:/Codex_project/JYD。执行依据为 [P-012 裁决](../../../../AI-problem/decision/P-20261212-012__stage03-gate.md)、[执行约定](../../../experiments/stage03/EXECUTION.md)及[原始验收合同](../../../docs/planning/STAGE03_POC_PLAN.md)。修订范围限定为八项独立原型及有针对性的联测。综合验收为 **PARTIAL**，方案取舍见[复审](REVALIDATE_DECISION.md)。

## 如何复查

PowerShell 7.6.9，Vivado 2025.2，Verilator 5.054，XSIM，项目隔离 Python、MSYS2、GNU、Spike、Berkeley SoftFloat/TestFloat。沿用[环境锁](../../../env/TOOLCHAIN_LOCK.json)与测试参考版本。Vivado 在已安装环境取得 Z 器件许可。无真实时钟源、官方最终型号、器件引脚或上板证明。原始运行记录在 v1/artifacts/stage03/r1，公开表中仅保存相对位置和摘要。原始安装和受限资料、编译后二进制、波形与 DCP 留在执行机。

~~~powershell
. ./v1/scripts/activate.ps1
$base="$env:LLJYD_VERSION_ROOT/experiments/stage03"
$py="$env:LLJYD_LOCAL/venv/Scripts/python.exe"
& $py -B "$base/check_reports.py" --local
if ($LASTEXITCODE) { throw 'audit' }
~~~

分批运行的顺序和参数已汇总到[完整入口](../../../experiments/stage03/replay.ps1)和[说明](../../../experiments/stage03/README.md)。验收使用真实分组执行。整合入口做语法与拒绝覆盖测试，未在第二台电脑从零跑完整轮。对已有结果直接用 check_reports.py，不带 --local 时仅验证公开摘要。每批 commands.json 和逐组日志给出参数、预期标志、退出码、耗时和文件摘要。主回归未修改黄金生成器或减量，额外二进制按种子复用前均核对摘要。原型 01–08 主 seed 分别取 20301–20308，每个再加 1 和 2。主批次 28 个变体各运行正常及随机 0–31 拍反压，08 再扫三个时钟比，总计 180 次回放。原始输入由六个字及 64 位黄金值组成。每个变体、种子、时钟和 ready 模式的二进制 SHA-256 及比对笔数与 a00cf59 归档一致。缓存跨配置另比较去掉命中预期的[输入哈希](poc-05/stimulus.csv)。

## 主回归

|项|已核对应答，含重复回放|可复查记录|
|---|---:|---|
|01|7,870,464|[周期](poc-01/results.csv) · [实际物理路径](poc-01/critical.csv)|
|02|23,302,656|[周期](poc-02/results.csv) · [延迟直方图](poc-02/latency.csv)|
|03|39,861,696|[软参考](poc-03/results.csv) · [慢模型](poc-03/slow.csv) · [TestFloat](poc-03/testfloat.csv)|
|04|18,009,216|[周期](poc-04/results.csv) · [额外时钟网格](poc-04/refine.csv)|
|05|62,920,704|[命中与周期](poc-05/results.csv)|
|06|1,070,016|[权限与原子](poc-06/results.csv)|
|07|7,455,744|[消融](poc-07/results.csv) · [边界枚举](poc-07/bounds.json)|
|08|2,783,538|[时钟与装载](poc-08/results.csv) · [软件](poc-08/software.csv) · [逐窗回读](poc-08/windowed.csv)|

合计 163,274,034 次应答逐笔比对。外层要求 Verilator 正例、lint、编译和 XSIM 均退出 0 且仿真标志正确。28 个首值翻转反例均以 3 退出且出现 MISMATCH，28 组 XSIM 各复核 256 笔。XSIM 的 Fatal 不一定产生非零退出码，[实际失败记录](FAILURES.md)说明了为何必须检查输出。逐组 runs、latency、evidence、paths、implementation_hashes 在各目录。SVA 覆盖停顿稳定、迭代边界、指针和授权子集。主运行 4096 拍无进展即失败，波形仅采起始窗口。所有数值是输入集上的观察，不作全输入空间或整核正确性担保。

## 额外交叉与剩余边界

- 03 的单精度结果及五标志与参考逐位比较，包含静态及动态模式、非正规数、相消、舍入进位、无穷和 NaN。额外 TestFloat 53 组共 31,747,632 笔，慢模型对 13 类参考库运算做交叉。分开记录 [cut3 六拍与九拍、新快路、训练端与 queue](SUPPLEMENT_RESULTS.csv) 的新运行。两种 FPU 切分分别重复核对额外浮点全集。所有额外次数单列，避免当成新增的唯一测试向量数。
- M8 由 Spike 对 8 条指令各跑 1024 对输入。06 使用 Spike 对照 1024 组原子序列，另有旧映射重读和串口、计时器定向反例。反转字节序的 08 读取在 index 1024 检出首差。见 [摘要哈希](EXTRA_HASHES.csv)。
- [联测](../../../experiments/stage03/links)对 A′ 与四槽 B 分别使用两个实际 M8 端点，旧 DIVU 被撤销、替代 MUL 被接纳。覆盖所有槽、1 次或 256 次 flush、迟返压力及代际相等，显式取消位在回绕时阻挡旧结果，退休端数据与标记逐笔比对。标签在队列入口外。主队列中的 FU 成熟仍由计数器驱动，未证明任意多笔异步完成、真实中断与所有重放顺序。
- 06→05→08 联测以外部提供 PTE、有效写、地址别名读、拒绝写、再读检查翻译、缓存和 SRAM 一致性。05 保留独立后备存储，08 接收已授权的字并逐字节核对，未实现共享物理 PTW 或 DDR 控制器。三组联测共 299,520 次应答，均有反压、反例及 XSIM 样本。详见 [额外回放](SUPPLEMENT_SIM.csv)。
- 软件使用原 9 项工作负载、ILP32F、显式单精度构建条件及原库，gd32vf103 上仅交叉构建 RT-Thread Nano 参考 BSP。检查静态段、栈帧、ELF 入口、对齐和文件内容。九个 ELF 的内存跨度合计 3,646,852 字节，独立窗口 61 个，共 4,558,574 次 SRAM 操作，包括文件内容、BSS、间隙和越界负例。每个程序都拒绝单窗放置。测试由宿主换窗，无动态峰值、完整执行、官方评分或实板结论。

## 物理和量化方法

[主表](SUMMARY.csv)按两种策略的每列最差值独立取值，资源取峰值。各层次的 physical.csv 分列含壳及 DUT。32 个物理变体含 03 限操作选择，另做独立输出裁剪、guard、写回、cut3 和 queue。01–07 同实验多配置在一颗 xc7z020clg400-2 内按独立端口和时钟并列放置。每批共用优化网表，Default 与 Explore 分别布局布线，Explore 加物理优化。08 单独实现，另有 8 ns 外设时钟和原 Gray 总线约束。OOC 引脚进入统一恒等 LUT 后再寄存，仍用 0.4 ns 输入输出预算。原实现中的输入保持问题须在真实壳复核。批次共享物理布局，不能相加当作整核资源或独立样本。跨轮[变化](CHANGE.csv)含测试壳、布局和逻辑的共同影响。

5 ns 首关要求两策略 WNS/WHS、脉宽非负，TNS/THS/TPWS 为零，无路由错误和未解释未约束端点。4.7619 ns 为 210 MHz 探索。时钟扫描为布线 DCP 的 STA，未逐频点重布线。按各自两策略共过的最短已测周期乘实测拍数算[配对时间](PAIRS.csv)。不合格变体即使可在慢时钟配对也不通过 200 MHz 首关。留意 OOC 的 HD.CLK_SRC、HD.PARTPIN_LOCS、ZPS7-1、RTSTAT-10 及 DSP 寄存告警。无独立人工审查、目标 H 时序签核、真实上板、整核 IPC、程序运行得分或创新等级结论。

## 补充批次与验收

主表 32 种配置中 10 种满足双策略 5 ns 数值条件。另有 27 种物理配置，含 4 个独立输出、2 个辅助单元、5 个切分实验、4 个并行浮点配置及 3 批各 4 种队列。合计 59 种配置，各有两条实现策略记录。并列配置共享 32 份布线 DCP，重复的 guard 只计一次。跨时钟检查另列。Route 35-39 表示该批中存在时序失败，逐通道最差值见下列各组表。四个中断恢复批次和启动日志错误见[故障与重测](FAILURES.md)。

|批次|输入及结果|判定与限制|
|---|---|---|
|[发射 X 级复查](poc-01/recovery.csv)|XSIM 三种子 983,808 次退休，按组复查 Verilator 周期与误判数。持续 ready 下从有效 X 到下次有效 X 共 305,444 对误判恢复，最大 5 拍|每个种子循环组末尾各一次缺少同组后继，未计入间隔。主组整条有效流无错误，错误路径执行仍待联测|
|[cut3](CUT_PHYSICAL.csv)|两种浮点、M8 预判快路和两种前移比较。五者最差 WNS 依次为 −2.214、−1.403、−0.176、−0.153、−0.352 ns|均失败。九拍另超出融合延迟上限。[离散时钟](CUT_SWEEP.csv)|
|[parallel2](PARALLEL_PHYSICAL.csv)|完整六拍 V0 在 Verilator 回放 71,609,328 笔，含同一额外浮点集。V1–3 分别为融合、除根、转换比较的输出裁剪。V0、V1 在 5 ns 失败，V2、V3 局部最差 +0.041、+0.077 ns|V0 额外抽查两份布线网表。V1–3 仅作物理定位。[时钟扫描](PARALLEL_SWEEP.csv)|
|[queue](QUEUE_PHYSICAL.csv)、[slot](SLOT_PHYSICAL.csv)、[drain](DRAIN_PHYSICAL.csv)|同一组 A′、B、二槽、八槽按批配对。每批 12,006,144 次应答。drain 的 A′、四槽、二槽通过 5 ns，八槽 −0.568 ns|[第一次隔离](QUEUE_PAIRS.csv)、[按槽归属](SLOT_PAIRS.csv)、[寄存读出](DRAIN_PAIRS.csv)保留全部负载。绝对与相对条件均达标的配对为 drain 的四槽 B 对 A′|
|[附加联测](SUPPLEMENT_SIM.csv)|原队列和 drain 各用两种配置做 M8 迟返，每批 199,680 笔。地址翻译与存储联测 99,840 笔。取消条件注错在两组均触发第 5 笔错误|[取消反例](CANCEL_FAULTS.csv)验证了 8 位代际回绕时仅按标签判定会产生错误提交。修正联测首拍复位后保留原断言|
|[辅助回放](AUX_RESULTS.csv)|guard 和写回共 2,175,936 笔。guard 的重复执行逐种子输入、正例日志、时序六项及资源相同|[辅助物理表](EXTRA_PHYSICAL.csv)中最差 WNS 分别 +0.733 和 −2.537 ns。独立 guard 仅覆盖一个旧操作和一个替代操作|

补充回放表共 141 条运行记录、261,106,512 次应答，含三次相同的 31,747,632 笔 TestFloat 回放。主表、辅助回放、网表抽查、X 级复查及逐窗读回各自计数。主回归、补充实验与分组输出保留实际失败记录，最终采纳正例以返回码 0、完成标志、无断言错误、计数与散列匹配为必要条件。取消条件注错、首值翻转与错端序为预期失败。跨工具比对与同机重跑的执行摘要见[补充哈希](REVISION_HASHES.csv)。

### 浮点关键路径

Default 的 76 位数据到规格化尾数延时 6.376 ns，其中布线 5.103 ns，占 80.034%。Explore 的限幅信号到指数延时 6.387 ns，其中布线 4.470 ns。合并单元 WNS 分别为 −1.418、−1.402 ns，TNS 分别为 −149.974、−145.238 ns。两策略的 WHS 均为 +0.098 ns，THS 及 TPWS 均为 0。六拍并行方案在 6.6666 ns 扫描点闭合，该点仅作比较。[路径明细](FPU_PATHS.csv)

对每份 DCP 分别按 16 组寄存器取最慢建立路径，各有 14 组负值。除规格化外，Default 的输入解包 aw 为 −1.196 ns、乘积级 −0.636 ns、累加级 u 为 −0.766 ns、末级舍入 −0.249 ns。Explore 的对应值为 −0.806、−0.703、−0.647、−0.316 ns。观察到前后级同时违例，下一次换实现需要联合核查严苛相消、完整乘积和所有级间扇出。单纯追加输出寄存会超出六拍上限。

使用 write_verilog 导出两份已布线 funcsim 网表，加载 glbl、UNISIM 和实际 bank，检查完整 V0 的 ir、ov、64 位返回与超时。XSIM 分别通过 1,448 笔，来源为 256 个原定向样本及普通 96 组、TestFloat 53 组每组等距抽取 8 条。两套输入相同，均包含 index 9 相消反例。功能网表未反标 SDF，频率判定依赖上述 STA。[网表和日志摘要](FPU_NETLIST.csv)

## V01–V13 闭环边界

|合同|本轮可确认|余项|
|---|---|---|
|V01|ALU、近旁路、JALR、X 恢复间隔及 M8|完整译码、错路径、异常组合|
|V02|算术、转换、比较和五标志，额外 13 类慢参考|全部 F 指令、FCSR、访存、FS 和时序|
|V03|队首标志、部分权限和返回|非法 CSR 访问、陷阱优先级与抢占|
|V04|队列深度、无重复授权属性、撤销、真实 M8 迟返和回绕注错|任意多 FU 同时返回与全系统外部副作用|
|V05|字节模型、错误响应、FENCE.I 与 SRAM 联测|多主总线、真实 DDR、I/D 一致性|
|V06|权限、TLB、4096 组旧页变更和 Spike 原子交叉，SC 额外重试 2 次|完整 PTW、PMP、跨页和共享物理锁|
|V07–08|Spike 抽检，环境锁和工具证据|ACT4/Sail、统一退休 trace、正式 DUT|
|V09–10|Nano 参考构建，九项精度、ABI、段与逐窗装载|任务、MSH、真实外设、动态栈堆、完整运行与原校验|
|V11|Z 器件双策略和布线后静态时序|浮点失败，H 未确认，整核预算与外部时钟待测|
|V12–13|DEFERRED|官方封包、板级验证、同位流 Linux 需实物、规范和独立授权|
