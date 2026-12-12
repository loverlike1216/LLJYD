# LLJYD v1 · Stage 01 开发环境报告

本机 Windows 工具链已搭建在 `E:\Codex_project\JYD`。PowerShell 7 统一编排项目内 MSYS2、xPack、Python venv 和原生 Vivado 2025.2。工具脚本、锁定依赖、测试源码及脱敏证据随开发分支同步。

**验收结论为 `ACCEPT WITH LIMITATIONS`。** 新的 PowerShell 进程完整复跑通过。七项核心测试、参考软件构建组及辅助工具组均 PASS，整次运行退出 0。可进入 Stage 02 路线规划，阶段启动等用户指令。

## 实测能力

- Verilator 5.054 真实执行 SystemVerilog 编译、Lint、C++17 仿真、断言、覆盖率与 VCD。Icarus 和 XSIM 分别复查同一计数器功能。
- xPack GNU GCC 15.2.0 与 Binutils 2.45 真实编译六组 RV32 ISA/ABI 样例，检查 Multilib、ELF 属性和反汇编。ELF、BIN、HEX、MEM、COE 实际转换成功。
- Spike 1.1.1-dev 在本机 MSYS 环境运行整数、M 与硬件单精度 F 程序，校验写入 HTIF `tohost` 的成功标志及提交日志。另运行三项上游 RISC-V ISA 样例。
- Berkeley SoftFloat/TestFloat 3e 通过五种舍入模式以及 NaN、Infinity、Subnormal 和浮点异常标志的用例。默认种子和操作集已锁定。
- Vivado 对候选器件 `xc7z020clg400-2` 实际完成综合、布局、布线。XSIM 显式检查通过，许可由对应工具步骤实际取得。候选器件验证记录可复查。
- RT-Thread Nano 3.1.5 引用上游 GD32VF103 参考 BSP 并完成实际链接。CoreMark-Pro v1.1.2743 的九项负载生成 ILP32F ELF，`core` 负载完成装载图像转换。计时、平台 I/O、正式负载运行和评分仍依赖正式硬件与 BSP。官方规定见 [竞业达杯赛题](https://univ.ciciec.com/jingyeda.html)。

## 限制对后续阶段的影响

可进入 Stage 02 技术路线规划，实际启动由用户下达。Stage 03 以后需补齐赛题平台资料、WSL 重启后的 Linux 主机验证、ACT4/Sail 参考链和实际 DUT。比赛器件、位流、综合时钟与系统性能等指标需要在对应正式环境验收。Vitis 能报出版本，包装命令返回非零，项目构建功能尚待确认。

完整验收记录见 [验证报告](ENVIRONMENT_VALIDATION.md)，来源、许可证和复现命令见 [环境复现指南](ENVIRONMENT_REPRODUCTION.md) 及 [第三方许可证](THIRD_PARTY_LICENSES.md)。待办和恢复顺序见 [Stage 02 交接](STAGE01_HANDOFF.md)。
