# LLJYD v1 · 未解决项

| 事项 | 状态 | 对 Stage 02 的影响 | 后续验收条件 |
|---|---|---|---|
| WSL 2 Linux 主机 | BLOCKED | Windows 便携环境支持当前路线规划。规划时保留 Linux 构建条件。 | DISM 3010，重启后检查 WSL 版本、虚拟化、发行版和项目内路径。见 [P-20261212-001](../AI-problem/problem/P-20261212-001__wsl-restart.md)。 |
| ACT4 的 Sail 参考链 | BLOCKED / PENDING_DUT | 可规划 ACT4 接入，DUT 设计及签核须等待配置和可用参考宿主。 | 已获取 ACT4。该提交要求 Sail 0.17.1 及相应 UDB 配置，发布二进制覆盖 Linux/macOS。补齐 Sail/UDB、内存映射、退出与中断宏，然后运行 ACT4。见 [P-20261212-002](../AI-problem/problem/P-20261212-002__act4-reference-host.md)。 |
| 竞赛平台与统一材料 | BLOCKED | 可规划与官方接口解耦的候选方案。正式引脚、工具版本、数字孪生模板和板级资源预算等待官方。 | 领取实验箱、器件和版本、CPU 接入规范、统一 COE、总决赛 Linux 细则。 |
| RT-Thread/CoreMark-Pro 运行集成 | PENDING_DUT | 已有可链接 ELF 证据供规划。 | 需要正式平台的 RT-Thread BSP、UART、可靠计时、工作负载校验、双精度软件库和正式运行验收。CoreMark 的 Newlib `nosys.specs` 链接只用于阶段构建能力。 |
| Vitis 项目运行 | NOT_VERIFIED | Stage 02 可基于实测 Vivado/XSIM 链规划。 | 如果官方要求 Vitis，再按正式版本复核本机包装器、工作空间和实际构建。 |
