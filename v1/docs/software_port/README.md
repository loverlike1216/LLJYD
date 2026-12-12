# 软件移植准备

Stage 01 软件证据来自 RT-Thread Nano 3.1.5 的 `gd32vf103-blink` 上游参考 BSP 和 CoreMark-Pro v1.1.2743 的 RV32 ILP32F 交叉链接。源码位置、版本和许可见 [官方资源记录](../../reports/environment/OFFICIAL_RESOURCES.md) 和 [工具锁](../../env/TOOLCHAIN_LOCK.json)。构建入口为 `smoke_test.ps1 -Test SOFTWARE`。

## 后续平台输入

- 官方内存地图、复位入口、UART 和定时器寄存器。
- BSP 启动、异常向量、调度上下文、tick 源及 UART 控制台。
- Newlib 系统调用和堆边界、CoreMark-Pro 计时接口及核实后的比赛配置。
- LLJYD DUT 验证、真实 FPGA 运行、MSH 命令交互、九负载结果和官方计时验收。

正式 BSP 的源码目录和接口由后续阶段决定。
