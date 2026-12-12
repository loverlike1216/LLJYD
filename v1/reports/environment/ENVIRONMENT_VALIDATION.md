# LLJYD v1 · Stage 01 验证

验收日期为 2026-12-12。原始执行记录位于本机 `v1/artifacts/environment`，每个自动运行目录包含 `results.json` 及按命令划分的日志。报告中的 PASS 均引用运行记录。输入程序和判据见 `v1/verification/env_smoke`。

源码提交 `b148bf86af4c0637af7cace1be92a7a0a29eeb67` 的最终运行目录为 `fresh-20261212-104450`。九组实测均通过，整次运行返回 0。见 [脱敏运行证据](RUN_EVIDENCE.json)。较早的复跑曾在 Spike 链接尚未完成时启动，随后的日志检查补齐了汇编和提交两种跟踪格式；原始失效记录仍保存在本机。

| 验收项 | 实测结果 | 已归档证据 |
|---|---|---|
| ENV-001 Verilator | PASS。多文件 SystemVerilog Lint、编译和 C++17 仿真，六组激励、SVA、VCD 和覆盖率文件。 | `rtl-cxx17/ENV-001` |
| ENV-002 GNU RV32 | PASS。六种配置真实产生 ELF32 与 C 对象，校验 ILP32/ILP32F 标志、匹配的 RV32 libgcc、ISA attributes、入口地址和反汇编。 | `rv32-abi/ENV-002` |
| ENV-003 Spike | PASS。三个自检程序退出 0，跟踪包含入口、HTIF 成功存储及 M/F 指令。另运行上游 `rv32ui/add`、`rv32um/mul`、`rv32uf/fadd`，三个样例均退出 0。 | `spike-trace/ENV-003` |
| ENV-004 SoftFloat/TestFloat | PASS。15 条定向用例按位匹配。对加、乘、除、FMA 的五种舍入分别实际运行生成器、计算桥和验证器。 | `floats-level1/ENV-004` |
| ENV-005 程序转换 | PASS。BIN、HEX 与 GNU objcopy 二进制一致。MEM 和 COE 反解为相同的小端字节流。还验证分离 VMA/LMA、入口地址、稀疏间隙、BSS、字宽填充和截断负例。 | `rv32-abi/ENV-005` |
| ENV-006 FPGA | PASS。XSIM 结束于 60 ns。Vivado 对候选器件运行综合、布局、布线，生成资源、时序、器件及路由报告。 | `fpga-console/ENV-006` |
| ENV-007 自动化 | PASS。Verilator 注入故障产生非零退出及断言 marker，Python 独立故障也产生非零退出及预期 marker。真实日志的两条负例均被记录为 EXPECTED_FAILURE_DETECTED。 | `rtl-cxx17/ENV-007` |
| ENV-008 独立进程复现 | PASS。新 `pwsh -NoProfile` 进程加载工程内环境，重跑 ENV-001 至 ENV-007、SOFTWARE、TOOLS，子进程退出 0。完整 bootstrap 再次执行也返回 0。 | `fresh-20261212-104450/results.json`、`bootstrap-rerun.log` |
| SOFTWARE 参考软件 | PASS。GD32VF103 的 Nano 3.1.5 参考 BSP 可链接。CoreMark-Pro v1.1.2743 九个负载产出 RV32 ILP32F ELF。 | `software-link/SOFTWARE` |
| TOOLS 基础和辅助工具 | PASS。CMake/Ninja 生成的 C/C++ 程序实际执行。Icarus 另行执行功能仿真，Yosys 生成综合网表，Z3 返回 unsat，DTC 向设备树编译并反编译。 | `host-tools/TOOLS` |

## 细节与边界

- 六组编译配置为 `rv32i/ilp32`、`rv32im/ilp32`、`rv32imf_zicsr/ilp32`、`rv32imf_zicsr/ilp32f`、`rv32ima_zicsr_zifencei/ilp32`、`rv32imafc_zicsr_zifencei/ilp32f`。volatile C 浮点操作和汇编确认实际出现 `fadd.s`。汇编另验证 `fmadd.s`、`mul/div`、`amoadd.w`、`fence.i` 和 CSR 指令。
- 浮点用 TestFloat level 1、种子 20261212。每个二元运算各 46,464 条/舍入模式，FMA 6,133,248 条/舍入模式，依结果位串和异常字节核对，共 31,363,200 条。另在最近偶数舍入下，由 `testsoftfloat` 的 slowfloat 比较 6,272,640 条，报告无差异。定向用例包含 subnormal 精确/不精确、NaN、无穷、除零、上溢、下溢和 FMA 单次舍入。
- CoreMark 链接选择 Newlib、`nosys.specs` 与上游 `NO_ALIGNED_ALLOC` 可移植选项。链接日志保留缺少系统调用的警告。输出用于 ELF 格式和装载能力验证。正式运行需要 BSP、计时、串口和运行库集成，赛务数据、迭代数、校验及算法保持原样。GD32VF103 参考 BSP 的上游链接脚本产生一个 RWX LOAD 段。
- Spike 同时启用 `-l` 和 `--log-commits`，记录 PC、指令编码、汇编、特权级、寄存器及访存提交。将来可按退休指令顺序与 DUT 比较，先按测试入口区分参考模型的复位启动指令，再处理 CSR、异常、访存及不同位宽。当前仅建立参考记录能力。ACT4 使用另一条 Sail 参考生成流程。
- 目标器件需官方确认。独立测试模块的 4 LUT、5 寄存器、0 失败时序端点和 0 路由错误只衡量工具可用性。详细见 [仿真与实现报告](SIMULATION_REPORT.md)。
