# Stage 01 工具预检与选型

| 预检项 | 查证与影响 |
|---|---|
| 赛题及软件需求 | 官方原题对应 RV32、自主 F、Verilator、本地 Vivado 生成 bit、Nano 3.1.5、CoreMark-Pro v1.1.2743，后续 Linux 条款见资源登记。当前阶段只核对开发与验收工具。 |
| 宿主能力 | Windows 有既有 Vivado 2025.2。PowerShell 7、Git、Python 可复用，E 盘为 SSD。WSL 缺少可运行发行版，Windows 平台允许先完成本地闭环。 |
| 工具部署 | [便携 MSYS2](https://www.msys2.org/docs/updating/) 和 [xPack RV32 Multilib](https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack/releases/tag/v15.2.0-1) 支持项目局部工具。实际安装版本及哈希已锁定。UCRT64 用于主机编译与 Verilator，MSYS POSIX 环境提供 Spike 所需的 DTC 和宿主 API。 |
| 参考验证 | [Spike 上游](https://github.com/riscv-software-src/riscv-isa-sim) 用于 ISA 自检与提交日志，Berkeley SoftFloat/TestFloat 作为浮点独立参考。[ACT4](https://github.com/riscv/riscv-arch-test) 依赖 Sail 与 UDB。 |
| 官方平台 | 用实际安装且可许可的候选器件验证 Vivado。正式板卡、模板、时钟目标与设备配置依官方资料确认。 |
| 后续 Linux | 启用已获授权的 WSL 2 Windows 功能，实际发行版验证受重启阻塞。QEMU、OpenSBI 和 Buildroot 已登记为候选，具体版本和启动条件待需求。 |

完成工具独立测试、端到端构建和新进程复跑后关闭本阶段验证。CPU 技术路线留待 Stage 02。
