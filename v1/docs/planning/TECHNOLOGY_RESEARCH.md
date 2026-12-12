# 影响选型的资料与证据

检索日均为 2026-12-12。关键词为 FPGA 时序、RV32IMF、长操作返回、精确异常、单舍入、Sv32、RTOS 和九项耗时。版本栏为实际查阅版本或当日分支，并非建议锁定版本。网页和论文仅引用与解释，版权归原权利方。代码许可描述限所查仓库或文件，若后续引入依赖须逐文件复核并单独登记。此次无第三方 CPU、FPU RTL 或论文图表引入。

|索引及来源|版本或定位|许可边界|观察及对 LLJYD 的影响|
|---|---|---|---|
|S0 [企业命题](https://univ.ciciec.com/jingyeda.html)|12 月 11 日版，五至八|企业材料限授权使用|三阶段计分目标不同，国赛统一位流约束优先。未将其他杯或往届板卡当条件|
|S1 [M](https://docs.riscv.org/reference/isa/unpriv/m-st-ext.html) / [F](https://docs.riscv.org/reference/isa/unpriv/f-st-ext.html) / [A](https://docs.riscv.org/reference/isa/unpriv/a-st-ext.html)|M2.0、F2.2、A2.1|RISC-V 规范 CC BY 4.0|高乘积有符号组合、除零与溢出，FMA 只舍入一次，原子序及受约束循环前进性进入断言。实现自行设计|
|S2 [Zicsr](https://docs.riscv.org/reference/isa/unpriv/zicsr.html) / [Zifencei](https://docs.riscv.org/reference/isa/unpriv/zifencei.html) / [RVWMO](https://docs.riscv.org/reference/isa/unpriv/rvwmo.html)|CSR 和 I 栅栏 2.0、内存模型 2.0|规范 CC BY 4.0|区分不读与不写、指令可见性和顺序。先做较强串行访存，不依赖弱序优化|
|S3 [Machine](https://docs.riscv.org/reference/isa/priv/machine.html) / [Supervisor](https://docs.riscv.org/reference/isa/priv/supervisor.html)|特权 1.13，陷阱、PMP、Sv32|规范 CC BY 4.0|A 可有推测更新，D 必须精确。拟让数据页更新受队首约束，优先正确性|
|S4 [IEEE 754](https://standards.ieee.org/ieee/754/6210/)|754-2019 公开说明|IEEE 版权所有|浮点术语及标准范围，未假定获得付费全文。具体编码、NaN、异常与舍入按 S1 和参考对拍|
|C1 [CV32E40P Pipeline Details](https://docs.openhwgroup.org/projects/cv32e40p-user-manual/en/latest/pipeline.html)|手册 v1.8.3|核心 SHL-0.51，手册仅引用|四级、有多周期停顿及 FPU 写端口冲突处理。A 参考短控制路径，B 通过分开完成与退休处理冲突，不能照搬其 OS 能力|
|C2 [CVA6 Issue](https://docs.openhwgroup.org/projects/cva6-user-manual/03_cva6_design/issue_stage.html) / [Commit](https://docs.openhwgroup.org/projects/cva6-user-manual/03_cva6_design/commit_stage.html) / [Scoreboard](https://github.com/openhwgroup/cva6/blob/master/core/scoreboard.sv)|设计手册及 master|所查文件 SHL-0.51|单写者、编号返回与顺序退休最接近 B。LLJYD 限四槽及快慢两路，拒绝把通用记分牌称创新|
|C3 [VexRiscv](https://github.com/SpinalHDL/VexRiscv) / [VexiiRiscv](https://github.com/SpinalHDL/VexiiRiscv/tree/dev)|master / dev README|两库 MIT|插件化旁路、缓存到单/非对称双发射、GShare/BTB/RAS、Sv32 提供 B/C 对照。采用显式 SV 参数与有限组合，不移植生成器或引用其跑分外推|
|C4 [Rocket MulDiv](https://github.com/chipsalliance/rocket-chip/blob/master/src/main/scala/rocket/Multiplier.scala) / [I$](https://github.com/chipsalliance/rocket-chip/blob/master/src/main/scala/rocket/ICache.scala) / [PTW](https://github.com/chipsalliance/rocket-chip/blob/master/src/main/scala/rocket/PTW.scala)|master 各模块|Berkeley/SiFive 文件级 BSD 类|可调展开、提前退出、缓存查找和页表机可分开验证。拟固定小型单 hart，不引入 Chisel、TileLink、相干协议|
|C5 [Ibex Decode and Execute](https://ibex-core.readthedocs.io/en/latest/03_reference/instruction_decode_execute.html)|latest，multiplier/divider|lowRISC Apache-2.0|FPGA 快乘与长除可有不同吞吐，适合单独扫描。不能把其面积推至有 F 和 MMU 的本核|
|C6 [Matthews、Gao、Shannon，Exploring Writeback Designs](https://www.fccm.org/past/2020/proceedings/2020/pdfs/FCCM2020-65FOvhMqzyMYm99lfeVKyl/580300a120/580300a120.pdf)|FCCM 2020，Taiga 对照|论文仅引述|比较提交缓存、按单元 ID 和分银行返回。给出检查例外安全与写回网络代价的理由，不借用论文 IPC|
|F1 [FPnew 论文](https://arxiv.org/abs/2007.01530) / [CVFPU FMA](https://github.com/openhwgroup/cvfpu/blob/develop/src/fpnew_fma.sv)|2020 预印本，develop|论文仅引用，FMA 文件 SHL-0.51|按精度确定内部扩展和前导零处理。仅做 binary32，不采用 transprecision、向量或上游 RTL|
|F2 [HardFloat Verilog Modules](https://www.jhauser.us/arithmetic/HardFloat-1/doc/HardFloat-Verilog.html)|Release 1，raw、round、divSqrtRecFN_small|文档和包按 Berkeley 声明|规格化中间量、末端舍入、逐位求商/根用作对照。拟用自定字段和余数界探针，不链接执行单元|
|F3 [SoftFloat](https://www.jhauser.us/arithmetic/SoftFloat-3/doc/SoftFloat.html) / [TestFloat](https://www.jhauser.us/arithmetic/TestFloat-3/doc/TestFloat-general.html)|3e，本机 RISCV 特化|BSD 类，仅验证|按位及五标志参考，slowfloat 二次核对。RV32 转换裁剪、NaN、比较另查 S1|
|X1 [DSP48E1](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/DSP48E1) / [RAMB36E1](https://docs.amd.com/r/2024.2-English/ug953-vivado-7series-libraries/RAMB36E1)|UG953，7 系列|AMD 文档及工具许可|25×18 有符号乘法和同步双端口存储约束拆分。仅作候选预算，移植时隔离推断和厂商封装|
|X2 [Vivado Timing Closure](https://docs.amd.com/r/2024.1-English/ug949-vivado-design-methodology/Timing-Closure) / [Design Analysis](https://docs.amd.com/r/en-US/ug906-vivado-design-analysis)|UG949 2024.1、UG906 在线|AMD 专有文档|先核时钟、例外、逻辑级、扇出和路由占比，再调整流水边界。本机工具 2025.2，命令以本机帮助和实际报告为准|
|O1 [Linux 启动契约](https://docs.kernel.org/arch/riscv/boot.html) / [Makefile](https://github.com/torvalds/linux/blob/v6.12/arch/riscv/Makefile) / [FPU 上下文](https://github.com/torvalds/linux/blob/v6.12/arch/riscv/kernel/fpu.S)|在线文档，v6.12 源码样本|Linux GPL-2.0 系列按文件|RV32 基线从 ima 开始，保存含 fsd。不能推定 F-only 可用通用硬浮点发行版。版本仅为检查样本|
|O2 [OpenSBI](https://github.com/riscv-software-src/opensbi/tree/v1.6) / [Generic](https://github.com/riscv-software-src/opensbi/blob/v1.6/docs/platform/generic.md) / [FW_DYNAMIC](https://github.com/riscv-software-src/opensbi/blob/v1.6/docs/firmware/fw_dynamic.md)|v1.6 示例|BSD-2-Clause，含单独声明|DT 平台和前级传参要匹配，先核 UART、定时器、M 固件所需 ISA，暂不锁定镜像|
|O3 [Nano](https://github.com/RT-Thread/rtthread-nano/tree/v3.1.5) / [CoreMark-Pro](https://github.com/eembc/coremark-pro/tree/v1.1.2743)|3.1.5 / 1.1.2743|Apache-2.0 及 BSP 文件条款 / EEMBC 接受使用协议|参考 BSP 不能当比赛 BSP。MITH 移植按 th_al.c 边界复核。上游报告流程与赛务耗时排名分开，不发布标准成绩|
|T1 [ACT4](https://github.com/riscv/riscv-arch-test/tree/0c9b3c90f4b0e0bd4c9c86bfb86422cdb3779fa2) / [Sail](https://github.com/riscv/sail-riscv/releases/tag/0.17.1) / [Spike](https://github.com/riscv-software-src/riscv-isa-sim)|本机锁、Sail 0.17.1|ACT 文件级 Apache/BSD，Sail 发布包引入前核许可证，Spike BSD 类|Sail 生成自检与 Spike 退休差分互补，不能据其中之一宣称认证完成|

### 调研结论和停止线

决定实现风险的证据来自赛务计分、真实本机编译、可复查算法和 FPGA 原语。参考开源核的配置组合证明值得比较的路径，无法证明同板同频竞争力。PowerShell、GNU、项目 Python 与公开文档足以支持规划。无必要增加外部服务。初步保留单发射、短返回网络、定点迭代浮点及参数化存储。是否增加双发射或激进缓存，等同条件轨迹和布局数据。论文级新颖性未确认。
