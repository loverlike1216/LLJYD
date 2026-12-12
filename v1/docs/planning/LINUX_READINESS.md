# Linux 能力矩阵 · 国赛附加题的条件路线

仅 N06/N07 为已知赛务约束。以下针对单 hart、RV32、MMU、S 态内核与 M 固件这一候选。裸机或 no-MMU 不能替代未公布的指定系统。技术依据见[调研 S1–S3、O1–O2](TECHNOLOGY_RESEARCH.md)。类别 H 表示若保留该目标，Stage 04 需要真实逻辑。I 为可保留接口，S 为软件移植，P 等平台，U 等赛务。必要性只在本方案内有效。

|能力|类别和优先级|实际实现或前提|验收关口|
|---|---|---|---|
|RV32IMA、Zicsr、Zifencei|H 必需|v6.12 构建样本从 rv32ima 起。A 含 LR/SC.W 和全部字 AMO，非只实现 swap|反汇编核、固件和根文件系统，原子竞争及栅栏测试|
|C、计数器|H 推荐|本地 ELF 含 C。可选整栈无 C，不能混接。提供 cycle/time/instret 低高半、访问门控与真实时基|跨字取指、计数回卷、U/S 权限|
|M/S/U、CSR 与委托|H 必需|misa、hartid、厂商/架构 ID、m/sstatus、medeleg/mideleg、xie/xip、xtvec、xscratch、xepc、xcause、xtval、satp、mcounteren/scounteren、FS/SD、MPRV、SUM、MXR、TVM/TW/TSR、xRET、WFI|嵌套 trap、U→S、S ecall→M、非法 CSR、返回和抢占|
|Sv32、TLB、PTW、A/D|H 必需|Bare/Sv32，叶与超级页、权限、失效、原子 PTE 更新|POC-06 加随机页表负例|
|PMP/PMA|H 推荐且本路线采用|暂 8 项，4 B 粒度，OFF/TOR/NA4/NAPOT，锁、全范围匹配、最低编号优先。M 默认规则与 S/U 未命中拒绝区分|固件区隔离、跨边界和 PTW 访问错|
|中断及 time|H 必需，P 地址|可单调读取的 64 位计数器，比较中断、软件中断与外部控制器。M 固件用 SBI TIME 注入 STIP，可选 Sstc|定时唤醒、cmp 高低字写、防重复、外设 claim/complete|
|F 与浮点上下文|H 国赛必需，S/U 待核|Nano 保存 32×32+fcsr，先急切保存。Linux 样本 fpu.S 有 fsd/fld，不能认为 F 等价 D|两线程交错改 frm/fflags，用户态 ELF 和固件反汇编不得越界|
|外存、串口、启动介质|I/P 必需|预留 DDR 桥、可寻址 RAM、UART、ROM、DTB 传入，容量与控制器待发|ROM 到 RAM 读写自检、校验和、时钟复位及串口环回|
|OpenSBI、DT、Bootloader|S/P 候选|复核 Generic 平台驱动和 SBI 版本，或选经验证前级加载器。DT 描述实际 ISA、MMU、CPU、timebase、memory、reserved-memory、中断与串口|核对驱动匹配、镜像不重叠、交接寄存器和启动日志|
|Linux 工具链及根文件系统|S/U|RV32 Linux GNU 或 LLVM、匹配 libc/ABI、init、console、DT 编译、可选 Buildroot。xPack 裸机不能代替|ELF ISA/ABI 与用户空间闭合，串口命令成功|
|扩展、资源和验收|I/U|预留外部启动、调试串口和扩展 IRQ，SMP、D、向量、Sstc 非默认|收到指定系统、介质和验收命令重审，严禁更换竞赛核|

## 翻译和内存序细则

1. 取指用当前权限，数据在 MPRV 有效时按 MPP 判定。有效 M 或 Bare 走物理保护。S/U 取 VA[31:22]、[21:12] 与 12 位偏移。Sv32 根来自 satp.PPN[21:0]，支持 34 位 PA。每层按 `base + VPN[i]×4` 读完整 32 位 PTE。PMA/PMP 或总线拒绝报原访问种类的 access fault。
2. V=0、W 且非 R、保留编码、最低层再指向下级、非叶 U/A/D 非零、一级叶低 PPN 非零等报 page fault。非叶向下，继承全局属性。4 MiB 叶用低 VPN 替代低 PPN。U 页只许 U 正常访问，S 对 U 数据按 SUM，S 永不得从 U 页取指。MXR 可读 X 页，写须 W，取指须 X。记录原请求 VA 及 12/13/15，访问错与 page fault 不混淆。
3. TLB 存 VPN、PPN、页级、G、U/R/W/X、A/D、ASID。首版 ASIDLEN 可实现 0，写 satp 串行并额外全失效，SFENCE.VMA 合法时保守全刷含全局，排空过期 PTW，禁止旧填充复活。每次命中重新检查有效权限。指令翻译 A 更新可按规范推测，但仅在合法、无副作用的页表 RAM，早期方案取指请求确认未取消再更新。数据更新等头。
4. 采用硬件更新 A/D，无 Svade 假设。权限通过后，物理锁保护下整项比较旧 PTE 后置 A，写时精确置 D。若值变化则重新读取重走，更新须先于相关访存可见。D=0 的 TLB 写命中必须重走更新。写穿或写回均不能使 walker 绕过更新。防止写缓冲、PTW 和 refill 互等。
5. 实现保守强序子集。原子仅对 PMA 允许的自然对齐字操作。AMO 包括 add/swap/xor/or/and/min/max/minu/maxu，返回旧值，锁跨读改写，权限按读写核对。LR 成功建立物理字保留，SC 核对地址、权限及保留，成功写一次返回 0，失败返回非零不写，任一 SC 清除。冲突写、外部主机、上下文切换需处理保留，不能因任意缓存替换永久破坏合法受约束循环。首版排除非相干 DMA。若平台有其他主机，要求 snoop 或互斥区域和有效失效通知。aq/rl 采用排空前序并阻止后序，配合 FENCE。不能把 ERR 后重试当原子。
6. 陷阱在 C 单点生效。M 态异常不向下委托，medeleg/mideleg 只开放实际支持位。SIE/SPIE/SPP 与 MIE/MPIE/MPP 配套恢复。对 STIP、SEIP、SSIP 做来源与可写位区分，WFI 允许保守实现，验证唤醒与屏蔽组合。RV32 读 time 用高低高重采，mtimecmp 先将低位置全一，再写高和最终低，避免瞬态过期。

## 启动与回退条件

样本路径为 ROM/前级校验并放置固件、内核、DTB → OpenSBI 或等价 M 固件设置 PMP/委托 → S 入口 a0=hartid、a1=DTB 物理地址、satp=0，RV32 镜像按 4 MiB 对齐并避开固件和设备 → 内核建立页表、时钟、串口和 init。FW_DYNAMIC 的上一级还需给 a2 对应信息结构。正式版本待定。

优先评估可合法配置的软浮点 Linux 内核与 ILP32 用户态，按对应版本关闭不兼容的内核 FPU 上下文，核对工具链 multilib、固件汇编、HWCAP、DT 描述和实际二进制，不隐瞒硬件能力、不改 CPU。若指定镜像硬需 D、其他 ISA 或更多内存，开新问题并重新评估同核代价，不私加第二套配置。当前没有内核构建、启动或兼容性 PASS。
