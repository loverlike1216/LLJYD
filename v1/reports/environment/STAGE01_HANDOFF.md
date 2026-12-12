# LLJYD v1 · Stage 01 交接

接手目标为 GPT-6.3 Astra，建议 Extra High。等待用户启动 Stage 02。工程根目录是 `E:\Codex_project\JYD`，仓库为 `loverlike1216/LLJYD`，环境开发分支为 `stage01/environment-setup`。对照 [当前检查点](../../../shared/CONTEXT_CHECKPOINT.md)、[项目状态](../../../shared/PROJECT_STATE.json) 及本机 Git 核对 HEAD。正式版本为 `v1`。

Stage 01 判定为 `ACCEPT WITH LIMITATIONS`。最新源码验证提交为 `b148bf86af4c0637af7cace1be92a7a0a29eeb67`，完整复跑在 `v1/artifacts/environment/fresh-20261212-104450`，[证据清单](RUN_EVIDENCE.json) 提供关键文件 SHA-256 与执行记录。当前可以进行条件化路线规划。

Stage 01 通过开发分支提交审查，创建时状态为 OPEN。对应 [GitHub PR #1](https://github.com/loverlike1216/LLJYD/pull/1)。

## 恢复顺序

1. 查看 [guide](../../../guide.md)，确认赛题目标、工作区权限、阶段分工和版本门禁。
2. 查看 [验收](../../../shared/ACCEPTANCE.md)、[阻塞](../../../shared/BLOCKERS.md) 与 [本阶段验证](ENVIRONMENT_VALIDATION.md)，按记录查本机输出。
3. 对照 [官方资源登记](OFFICIAL_RESOURCES.md)，重新核实组委会新增材料后再冻结任何依赖官方模板、器件或 Linux 的设计假设。
4. 宿主环境用 [复现入口](ENVIRONMENT_REPRODUCTION.md) 恢复。默认 Windows PowerShell 7、MSYS2/xPack 与本机 Vivado 2025.2。

## 可以用于 Stage 02 的事实

- RV32 I、M、F、A、C、Zicsr、Zifencei 的样例组合及 ILP32/ILP32F 已实测编译、链接和 ELF 属性。xPack 用于 bare-metal。
- Verilator、XSIM 与 Icarus 通过可比的计数器用例。Vivado 候选器件批处理通过综合和布线。正式比赛工程的器件、引脚、孪生接口和可达到的 CPU 时钟以官方资源及正式验证为准。
- SoftFloat/TestFloat 支持后续独立的单精度参考验证，包括五种舍入与异常标志。Spike 日志可作为参考模型输入证据，待 Stage 02/03 决定 DUT 的提交跟踪格式。
- Stage 01 图像工具验证 ELF 装载段、大小端、地址和零填充，正式比赛的指令与数据存储器布局需依官方模板单独验证。
- RT-Thread Nano 3.1.5 已在上游 GD32VF103 参考平台配置下链接，CoreMark-Pro 九项负载已用 Newlib 裸机库产生 ILP32F ELF。它们为软件工具测试，计时、系统调用和正式运行证据需后续 LLJYD SoC/BSP。
- WSL 2 已启用 Windows 功能，等待重启。ACT4/Sail 参考生成、正式 DUT 接入与 Vitis 项目可用性仍需核实。
- Linux 附加题须使用与 CoreMark-Pro 同一 CPU 实现。最终 Linux 规范待通知。

## 待做的路线决策

CPU 发射与流水线、分支和冒险策略、浮点运算机制、Cache、MMU、访存与 SoC 接口、官方板级集成、Linux ISA/特权要求及启动链均待后续确认。Stage 01 候选 part、参考 BSP 和样例 ISA 参数只属于各自验证场景。任何正式实现从后续执行合同启动。
