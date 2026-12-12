# 验证架构与失败合同

所有 V 项为待执行。层次为独立参考 → 模块 → 提交事件 → SoC → 真实平台。引用 [R 段与 N 段](REQUIREMENTS_TRACEABILITY_MATRIX.md)。每轮记录 source tree、编译参数、seed、工具锁、输入哈希、预期、实得、超时、命令、退出码和失败首例。关键项要求至少两种证据，禁止以环境 PASS 替代 DUT。

## Commit Trace v0 草案

一行一个 JSON 事件，可从二进制监视器离线转换。保持原始未掩码副本，数值以定宽十六进制表示，缺失值 null。序号 seq64 从复位对齐点起每事件递增。instret 只在 retire 加一。

|字段|比较语义|
|---|---|
|hart、seq、kind、pc、npc、insn、ilen、priv_before/after|kind 为 retire、sync_trap 或 irq，压缩保留原 16 位。取指失败可无 insn，irq 无指令，pc 为被中断的下条|
|gpr/fpr|bank、index、data32、we。无 x0 写。浮点按位，不能容许误差|
|csr[]、frm、flags_delta、fflags_after|记录显式写和隐式变化，addr、before、after、mask。fcsr 与 frm/fflags 别名归一化，FS/SD 与委托分开核对|
|mem[]|VA、PA、size、byte_enable、read/write、原始数据、设备属性、AMO、SC 成功。比较架构 Store，不能拿物理 refill/writeback 代替。PTW 的 A/D 单独查|
|trap|interrupt、cause、tval、epc、target_priv、vector、status。失败指令无普通目的、minstret 或存储写入|
|诊断|cycle、预测 PC、CQ tag、kill、cache、TLB 状态，只用于失配定位|

1. 固定 ISA/priv、PMP、RAM 清零与装载段哈希、reset_pc、寄存器初值和测试入口。Stage 01 的 `spike -l --log-commits` 含反汇编行和数字提交行，只用后者计数。丢弃启动 ROM 前须以双方约定入口及状态快照对齐，首条不符即停，不能搜索后续相同 PC 重新同步。
2. 逐事件推进 Spike，原始日志没有暴露的 trap、隐式 CSR、写掩码与权限变化必须由受控 step 包装器、参考快照或独立内存监视器补足。只由反汇编反推不能签核。配置不同的 WARL、保留字段需逐位列出规则与来源，未覆盖字段显式 NOT_VERIFIED，不得全局忽略 CSR 或 NaN。
3. 初始关闭外部异步输入。中断按约定退休序号挂起，由同一设备脚本注入两侧，比较可接受边界和 trap。读取 time/cycle 或有副作用的 UART 由统一重放值喂参考，实际时钟和设备时序另用 SoC 计分板检查。SC 偶发失败先固定冲突和保留事件，允许行为集合单独检查，不能随意跳过失配。FP 标志在退休后比较增量与累计值。
4. 每次正常或陷阱事件检查状态增量，每 256 条及退出核对完整可见状态和写过的内存。失配保存前后各 32 事件、VCD/FST、首差、seed、二进制与输入，缩到最小程序。遇重复提交、无边界活动、意外退出或缺签名立即失败。给定有界存储模型下 4096 拍无进展触发诊断，明确 WFI/设备等待另有超时合同。

## 验证矩阵

|ID|输入与观测|独立证据及通过条件|关联|
|---|---|---|---|
|V01|ALU 全 op，x0，移位 0/31，立即数，乘除极值，JALR 与对齐|整数精确模型 + Spike，所有位及 PC 一致，检查 q×d+r|P01–02、R01|
|V02|26 条 F 按类，±0、s/qNaN、无穷、最小/最大非正规、半 ULP、溢出与消去，五模式与动态|RISCV SoftFloat + TestFloat 向量与 slowfloat/精确整数独立复核，结果和五标志零差异|R02–04|
|V03|CSR 零源和只读、frm 写后读、FS Off、异常/中断碰撞、xRET|Spike 状态和 SVA，非法无副作用，fcsr 顺序无丢位|R01–03|
|V04|RAW/WAR/WAW、同拍写回、错预测、双路完成、满槽回绕、kill 与迟返|顺序解释器/Spike + SVA，覆盖所有可达槽和异常先后，按序一次退休|P01、R01|
|V05|Cache、预测、总线、字节写、并发 refill、错误注入、FENCE.I 自修改|字节内存模型 + 协议断言 + 两模拟器，数据及 PC 一致，0 重复传输|P03、R04、N03|
|V06|PMP/翻译、跨页取指、A/D 竞争、SFENCE、LR/SC、AMO、委托|独立页表遍历器和 Spike 可比子集，权限矩阵、失败地址和内存一致，无死锁|N06|
|V07|手写、约束随机程序与已有上游样例|逐条 trace + 独立终态签名，所有适用事件一致，注入错误可被定位|P01、R01|
|V08|ACT4 选适用规则，Sail 0.17.1 生成自检 ELF|匹配 UDB、test_config、链接布局、sail.json、rvmodel_macros 中输出、退出和中断，先参考运行再 DUT，检查实际选集与排除原因|认证补充，现 BLOCKED / PENDING_DUT|
|V09|ROM、SRAM、DDR、UART、Timer、GPIO、IRQ、Nano 启动，嵌套中断及任务切换|协议 BFM 与固件断言，再用真板控制台、MSH、两个任务浮点状态隔离和时钟校准|N02|
|V10|九项按 N03a–i 完整输入、-c1 -w1、同轮记录|原校验、无错误输出、计时有效且迭代一致。检查 parser 错误路径、双精度库、堆栈水位及 UART 丢行|N03–05|
|V11|Vivado 约束、综合、place/route、多时钟、实现策略|层次资源、WNS/TNS/WHS/THS、时钟交互、CDC、脉宽、DRC、路由和例外逐项审查，符合[指标卡](PERFORMANCE_TARGETS.md)|R07、全系统|
|V12|训练与正式的版本隔离、封包、显示、台架、同核核验和文档审计|官方回执和逐项录像/串口/烧录哈希。原始证据本机保存，公开只脱敏|G、P、R、N|
|V13|指定 Linux 镜像和介质、启动命令、交互、计时及同 bit|真板启动至要求状态，专家核验和实际交互记录完整|N06–07|

先 lint、正例、故障注入，再随机回归、覆盖归档和跨模拟器。每个指令类别、五标志、有效舍入和错误路径都必须有被击中的用例，空集、零测试、静默超时、缺关键字段或仅宿主机运行都不能记 PASS。ACT4 通过也不等于完成所有特权、微架构、平台或正式认证。
