# Stage 04 依赖与后续里程碑

先决条件为 Stage 03 按[实验合同](STAGE03_POC_PLAN.md)取证、复核问题哈希、确认回退及用户授权。以下是拟议目录和任务分解，只有实际实现时才建文件。保持现有环境 smoke 和 Stage 02 探针，与产品完全隔离。

```mermaid
flowchart TD
 A[配置 类型 复位 时钟] --> B[接口断言 与 参考事件]
 B --> C[RF 整数 M 分支]
 B --> D[FPU 分组与舍入]
 B --> E[物理总线 SRAM 设备模型]
 C --> F[队列 冒险 CSR 精确异常]
 F & D --> G[IMF 核差分]
 E --> H[Cache PTW PMP 原子]
 G & H --> I[完整核及特权回归]
 I --> J[SoC Timer IRQ UART DDR]
 I --> K[初赛 分区官方适配]
 J --> L[RT BSP 与九项集成]
 J --> M[固件与 Linux 条件移植]
 L & M --> N[统一构建与实板核验]
```

|拟议 v1 路径|职责与依赖|
|---|---|
|configs/、platform/|一个版本化 manifest 描述 ISA、缓存、队列、时钟和映射。local、训练与正式分离，先模式校验再生成 SV 包、链接布局和 DT 常量|
|rtl/core/|types、前端、RF、ALU、M、Hazard、CQ、CSR 与 trap，依赖配置与接口包|
|rtl/fpu/|拆包、对齐、FMA、迭代、转换、舍入和封装，仅依赖公共 tag 和类型|
|rtl/memory/|LSU、PMA/PMP、原子、TLB、PTW、缓存、仲裁与协议桥，不能回调仿真模型|
|rtl/soc/、rtl/adapter/|UART、Timer、IRQ、GPIO、RAM 和 SoC Top。仿真与 FPGA 外部接线分开，板壳只接显式接口|
|constraints/、platform/|XDC 时钟、生成时钟与例外各有来源，平台模板按授权本机管理，约束不能进入核心|
|verification/|unit、core、soc、formal、monitors 和 golden，保留 env_smoke。参考库与 DUT 源清单互斥|
|firmware/、software/|启动、trap、链接脚本和可许可 M 固件。Nano BSP、MITH 适配、镜像、DT、Linux 构建记录依赖 manifest|
|scripts/、docs/、reports/、artifacts/|PowerShell 调度，Python 生成/比对/审计，Tcl 管 EDA。原始二进制和第三方放忽略目录，提交报告摘要与来源|
|deliverables/|按 preliminary/regional/national、模板版本和构建 ID 生成私有材料。开发分支只跟踪清单和打包逻辑|

## 实现约定

- SystemVerilog 可综合子集，包先于使用者，显式 filelist，禁止隐式网络、依赖编译顺序的宏污染及产品 DPI。模块与文件同名 lljyd_*，类型 _t，状态 _q/_d，复位 _ni，方向 _i/_o。组合先给默认，时序用非阻塞，每个状态单写者。立即数扩展、符号、截位和枚举编码显式。断言和覆盖在 verification 或 bind，仿真专用文件不能入综合。
- 只保留经过验证的配置组合。静态检查 tag 宽、容量幂二、VIPT 页内索引、MTIME 频率、复位对齐、内存重叠和启用 ISA 依赖。不同语言由单一配置生成并核对哈希。跨域仅通过 FIFO 或完整握手，禁用逻辑门控时钟。推断 BRAM 和 DSP 必须以综合网表确认。
- 第三方代码保持原始来源、许可和变更清单，不放自主 RTL。禁止识别评分 PC、固定签名、硬接结果、改 workload 或使用仿真捷径。环境探针不得直接作为正式执行路径。复用实验思想时经接口审查、独立重测并标来源。

## 集成顺序及出口

|批次|最小可合入结果|关口和失败处置|
|---|---|---|
|04.0|批准配置、接口包、源清单、独立监视器及负例|两工具解析一致、空用例失败，校验配置冲突|
|04.1|顺序整数+M、SRAM、精确 trap、阻塞开关|V01/03/04/07，先保守参考再开 B。官方未发仅标本地子集|
|04.2|接 F 和 fcsr，完整 RV32IMF、CSR 与返回|V02–04/07，五舍入、混合中断及错路无副作用|
|04.3|预测、缓存、原子、MSU 和 Sv32 依次启用|每步对比上一配置 V05–08。封锁未验功能，ACT4 未齐单列|
|04.4|SoC、外存、计时中断、UART、显示与 BSP|V09，验证时基、双向中断、内存和浮点上下文|
|04.5|接实际壳、九项与统一启动配置|V10–13，审计镜像、同一性、时序及实测依赖。板级工作另按授权|

Stage 05 做跨配置全量验证与平台实测，Stage 06 独立复核证据、提出保留或否决项，Stage 07 做配对优化和回归，Stage 08 复核交付、使用授权、同位流及总体验收。各阶段不自动切换，不另开工程版本。
