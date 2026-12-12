# LLJYD v1 · 建议系统边界

一个 32 位小端单 hart，一条架构写回路径，支持一条整数/控制操作与在途的迭代或流水运算重叠。国赛目标配置在 RT 计时和 Linux 间保持不变。具体建议尚待用户与原型复核。

```mermaid
flowchart TB
 subgraph CPU["CPU Core"]
  P["PC / BTB / BHT / RAS"] --> FT["取指、对齐、译码"]
  FT --> RF["GPR / FPR / Issue"]
  RF --> X["ALU / Branch / M"]
  RF --> F["FPU / flags"]
  RF --> L["LSU / AMO"]
  X & F & L --> Q["4 entry completion queue"]
  Q --> C["单退休 / trap / CSR"]
  C --> RF
  C --> P
  C -->|授权| L
 end
 subgraph MEM["Memory and Bus"]
  T["ITLB / DTLB / PMP"] --> PT["PTW"]
  I["I cache or SRAM"] --> A["物理仲裁"]
  DC["D cache or SRAM"] --> A
  PT --> DC
 end
 FT --> T
 L --> T
 T --> I & DC
 A --> B["Boot ROM / RAM / DDR bridge"]
 A --> M["UART / Timer / IRQ / GPIO"]
 M -->|中断| C
 B --> AD["仿真模型或正式 Adapter"]
 M --> AD
```

1. 核只见虚拟 I/D 请求、响应、特权和中断，页表及物理保护与缓存共同实现。物理口分普通存储与设备。前两赛段可直接走低延迟双口 SRAM 包装。正式平台接口无论 Harvard 还是统一总线，差异留在桥。
2. FPGA Top 负责时钟源、复位树、板级同步与官方壳。仿真 Top 复用相同核与物理接口，替换 RAM 时延、外设 BFM 和退出观测。仿真专用探针不得参与综合，避免时序结果污染。板级模板可能只接 CPU，不能强加自定义 SoC 外壳。
3. 软件链为启动 ROM → 选择已授权镜像 → M 态初始化 → Nano BSP 和 MSH / M 固件转入 S 态。前者用 UART 命令运行原负载，后者预留 DTB、SBI 和外存。启动选择为数据或介质，不能通过重综合改变核心。
4. 竞赛适配输入是平台 manifest，包括模板哈希、顶层端口/方向、读延迟、复位向量、地址单位、byte enable、端序、时钟、COE 宽深、UART、计数器与显示。缺项禁止生成正式提交。仿真使用单独的 local manifest。

## 里程碑与关联

[赛事配置](COMPETITION_PROFILES.md)约束启用组合。[CPU](CPU_MICROARCHITECTURE.md)、[算术](FPU_ARCHITECTURE.md)、[存储](MEMORY_SUBSYSTEM.md)、[接口](INTERFACE_SPECIFICATION.md)描述同一路径。[Linux](LINUX_READINESS.md)约束访存、陷阱和固件。[指标](PERFORMANCE_TARGETS.md)与[验证](VERIFICATION_PLAN.md)决定保留哪些优化。仅授权规划，目录图和接口均为待实现合同。
