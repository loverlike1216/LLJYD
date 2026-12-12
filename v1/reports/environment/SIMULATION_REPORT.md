# Stage 01 仿真与实现报告

LLJYD v1，Windows 11 Build 26300。用于环境验证的顶层为 `env_counter` 与 `counter_tb`，约束为 10 ns 时钟及 1 ns 输入和输出延迟。FPGA 工具验证选择本机支持的 `xc7z020clg400-2`。

## RTL 仿真

- Verilator 5.054。运行 `smoke_test.ps1 -Test ENV-007`。多文件 SV 包、参数化计数器、C++ 驱动、Lint、VCD 和 `counter-coverage.dat` 都经过实际运行。计数器覆盖复位、最大 4 位值、加法回卷、进位、保持、继续累加及再次复位。
- 普通输入退出码为 0，指定故意出错输入触发 `LLJYD_EXPECTED_ASSERTION`，返回非零并由外层验证捕捉。真实日志在 `v1/artifacts/environment/rtl-cxx17`。
- XSIM 2025.2。经 `xvlog`、`xelab`、`xsim -runall`，六组检查均通过，仿真在 60 ns 正常结束，并产生 VCD 和 WDB。日志在 `v1/artifacts/environment/fpga-console/ENV-006`。
- Icarus Verilog 13.0 独立执行同一功能激励，真实日志在 `v1/artifacts/environment/host-tools/TOOLS`。此验证覆盖测试所用语法与功能，工程级语言覆盖待后续验证。

## FPGA 批处理实现

```powershell
.\v1\scripts\smoke_test.ps1 -Test ENV-006 -FpgaPart xc7z020clg400-2 -Run fpga-repro
```

Vivado 2025.2 build 6299465 成功获取 Synthesis 与 Implementation 功能许可，执行 synth、opt、place、route，生成综合及布线 DCP。布线报告有 14 条可布线网络全部连接，路由错误 0。使用 4 个 Slice LUT、5 个 Slice Register。最终 setup WNS +0.273 ns，hold WHS +0.245 ns，TNS/THS 均为 0。该时序数据只对应此计数器和该次约束。正式 FPGA 引脚、位流、硬件、系统性能与比赛计分属于后续阶段。

结果为 PASS。编译、仿真和布线的原始证据保存在 `v1/artifacts/environment/fpga-console/ENV-006`。其中 `installed_parts.txt` 是实际工具枚举，`route_status.rpt`、`utilization.rpt`、`timing_summary.rpt` 是真实 Vivado 输出。综合报告和波形文件随完整复现再次生成。
