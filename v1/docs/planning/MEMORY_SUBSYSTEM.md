# 存储、控制流与平台适配

条件化方案，U01/U02 未解决。先保留 SRAM 直连路径与外存缓存路径，核心只暴露[内部合同](INTERFACE_SPECIFICATION.md)。以下数值只作本地探索。

## 存储选择和参数扫描

|对象|首试值和扫描|取舍与观测|
|---|---|---|
|前两段 I/D|按壳延迟用独立 SRAM，旁路 Cache 作为对照|测零/一/多拍返回，ROM 只读，字节写掩码和读写冲突按模板。确定为固定片上低时延时不增缓存级|
|国赛 I$|8 KiB、2 路、32 B 行，扫描 4/8/16/32 KiB，1/2/4 路、16/32/64 B|假定小热循环与大库并存。线性流可试下一行预取，默认关。看错路径字节、MPKI 和周期|
|国赛 D$|8 KiB、2 路、32 B，扫描 4/8/16/32 KiB，1/2/4 路|先写穿、写缺失不分配、单未决写等应答，比较写回写分配。前者易定位错误，后者改善外带宽但脏驱逐、DMA 与精确错误难|
|替换和端口|无效优先，双路每组一位 LRU，4 路树 PLRU|每路独立同步数据阵列，tag 单独，命中与 refill 冲突优先完成 refill，禁止依赖未定义 read-during-write|
|排队|1 个 D 请求，I/D 各 1 个 miss 槽，1 个待授权写描述|再扫 2 读、0/1/2/4 项写缓冲。只有确定不失败的普通内存才试退休后排队，按物理地址和掩码前递或阻塞，设备强序|
|预测|256 个两位饱和计数器，64 项直接映射 BTB，8 深 RAS|扫 BHT 0/128/256/512/1024，BTB 0/32/64/128，RAS 0/4/8/16。对照静态向后取、局部 bimodal 和历史异或 gshare|
|ITLB/DTLB|各 8 项全相联，4/8/16 对照，单共享 PTW|测命中周期、超级页、CAM 扇出、PTW 阻塞和竞争。超时序改分组或加拍|

首试 8 KiB / 2 / 32 B = 128 组。4 KiB 页内偏移 12 位覆盖 index[11:5] 与 offset[4:0]，允许 VIPT 同步读阵列并行查 TLB，物理 tag[33:12] 命中且权限通过才可使用。每路容量超过 4 KiB 必须改 PIPT 或提高相联度并重新量时，禁止跨页索引直接套用 VIPT。8 KiB 数据阵列理论下界两块 RAMB36，按每路 1024×32 分开推断，tag/valid/替换、宽度转换、复用与读口另算。首试两缓存数据共四块下界，真实数以综合为准。

```mermaid
stateDiagram-v2
 [*] --> Lookup
 Lookup --> WaitHead: device or write
 WaitHead --> Access: permitted
 Lookup --> Reply: permitted hit
 Lookup --> Miss: read miss
 Miss --> Evict: dirty victim in WB variant
 Evict --> Fill: write accepted and acknowledged
 Miss --> Fill: clean
 Fill --> Replay: all beats OK
 Replay --> Lookup
 Access --> Reply: response
 Fill --> Error: bus error
 Access --> Error: bus error
 Error --> Reply: fault no install
 Reply --> [*]
```

行回填期间 valid=0，检查 ID、拍数、末拍和错误，失败不安装。写穿命中待 B 响应成功后改缓存，失败作废并 trap。总线若不能提供失败无副作用保证，禁止自动重放设备写，将不可恢复错误独立上报。写回候选在脏写失败时保留脏数据并停机诊断，未定义错误处置前不得启用。无 DMA 一致性承诺。FENCE 排空读写和设备，FENCE.I 等存储可见、必要时清写 D、失效 I 与预取并重取。SFENCE.VMA 处理翻译，与 I 栅栏区分。地址翻译与原子详见 [Linux](LINUX_READINESS.md)。

预测以 PC>>1 索引，BTB 需完整剩余 tag、目标、类型、长度。无 tag 命中取顺序 PC，D 校正长度和假命中，X 解析条件与间接目标。JAL/JALR 按 x1/x5 提示压入/弹出 PC+长度，先用退休更新，RAS 空退 BTB，溢出丢最老，错误不改变架构。BHT 初始弱不取，C 更新实际结果，gshare 保存预测时索引。跨地址空间切换清预测状态作为初始策略。预取不得跨无权限页、访问设备、抢占需求请求或触发架构异常。

## 总线及物理互连

内部采用窄请求响应，设备可接 AXI4-Lite，DDR 优先 AXI4 INCR。若官方给 AHB-Lite 或同步 BRAM，则只替换桥。AXI4-Lite 不适合长回填，AHB 单主简单但不能假定平台提供。初版共享物理口一次一笔，读写通道独立握手，AW/W 可任意先后，各自保持至握手，均结束才等 B。读到 RLAST 且所有 RRESP 正常再完成。行按总线拍宽对齐，32 B 行接 32 位总线 8 拍，64 位为 4 拍。不得跨 4 KiB，设备单拍、禁止合并或预取。PA 高位不能直接截断。

仲裁顺序以已锁原子事务优先，其余 I、D、PTW 轮转并记录最长等待。PTW 发起物理请求不能再进 TLB，阻塞的虚拟请求不能持有回填资源或总线锁。为 walker 留独立物理请求槽。PTW、AMO、CPU 读写经同一数据一致点，裸 DDR 旁路读旧页表禁止。FIFO 请求和应答分离，锁定前确保可收响应。DDR 初始化完成经同步后释放启动，遇外设异步使用桥，不以 false path 掩盖 CDC。

## 暂定本地物理地址与中断

|区域（含端点）|属性与示例寄存器|中断|
|---|---|---|
|0x00010000–0x0001ffff|64 KiB Boot ROM，示例 reset_pc 0x10000，只读可执行|—|
|0x00100000–0x0013ffff|256 KiB SRAM，候选镜像/测试，不保证板上容量|—|
|0x02000000–0x0200ffff|设备，MSIP +0，mtimecmp +0x4000，mtime +0xbff8|MSIP 3、MTIP 7|
|0x0c000000–0x0fffffff|外部中断控制器候选 PLIC 兼容窗口，优先级、pending、enable、阈值、claim/complete|MEIP 11、SEIP 9|
|0x10000000–0x10000fff|UART，双向，拟采用已验证驱动可描述的寄存器布局|源 1|
|0x10001000–0x10001fff|GPIO/LED/数码管，数据 +0、方向 +4、状态 +8，显示交壳适配|源 2|
|0x80000000–0x87ffffff|128 MiB RAM 仿真示例，正常可执行、原子允许。实际 DDR 未知|—|

空洞与越界返回访问错，设备不可执行。模板若 I/D 地址重叠，按端口和用途独立译码。COE 先校验原文件 SHA、radix、宽度、行数、端序、索引基址与 reset_pc，再用仿真首字、末字、跨字节及签名核对。只装载原文件，禁止重写测评内容。当前 Stage 01 默认软件链接起点与示意 ROM 可能重叠，正式程序必须重新链接，验证 LOAD 段与实际内存清单。
