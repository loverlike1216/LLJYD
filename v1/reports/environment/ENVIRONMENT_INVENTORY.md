# LLJYD v1 · 本机开发环境清单

检测日期为 2026-12-12。检测地点为用户确认的 `E:\Codex_project\JYD`。用 PowerShell 7 执行系统探测、下载和验证。已用 Git 初始化、文件写入和实际构建验证工程目录的读写权限。

## 宿主

| 项目 | 检测结果 |
|---|---|
| 系统 | Windows 11 专业版，10.0.26300（Build 26300），64 位 |
| CPU | Intel Core i9-13980HX，24 物理核心、32 逻辑核心 |
| RAM | Windows 可见 15.62 GiB，初检可用 4.16 GiB，检测值随运行负载变化 |
| 虚拟化 | Windows 报告 `HypervisorPresent=True`。当前 WMI 的处理器虚拟化、VM Monitor 及 SLAT 字段为 False。WSL 2 的可运行性以重启后的发行版测试为准。 |
| 工程盘 | E:，NTFS，WD Blue SN580 NVMe SSD |
| 并行能力 | Verilator 驱动构建已用 4 个任务，Vivado Tcl 限制 4 线程，Spike 源构建最高使用 10 个 make jobs。重复搭建参数默认 6，以降低 16 GiB 主机的内存压力。 |
| 权限 | 普通 Codex 终端未提升。WSL 功能探测要求提升。用户授权后，通过单独提升进程运行 DISM，两个功能的退出码均为 3010。 |
| WSL / Linux 宿主 | 初检 `wsl --version` 与 `wsl --list --verbose` 均报告 WSL 未安装。DISM 已启用 `VirtualMachinePlatform` 与 `Microsoft-Windows-Subsystem-Linux`，当前等待重启，无可运行 Linux 发行版证据。 |
| Git / 网络 | GitHub、MSYS2、AMD、PyPI 和赛题域名可访问。Git HTTPS 本地凭据可用于指定仓库。匿名 GitHub REST 首次触发限流，Git 协议及发行页可用。 |
| 本机资料 | 工程根下已有 `AX7020` 资料，保留在本机。 |

初检卷容量及空闲空间为下表，单位 GiB。

| 卷 | 总容量 | 初检空闲 |
|---|---:|---:|
| C: | 451.80 | 203.85 |
| D: | 400.00 | 131.70 |
| E: | 831.50 | 141.74 |
| F: | 100.00 | 29.73 |
| G: | 100.00 | 61.98 |

## 工具环境

| 工具 | 版本、位置或覆盖 |
|---|---|
| PowerShell / Git / Python | 7.6.9 / 2.55.0.windows.5 / 3.10.11。复用宿主，Python venv 独立，阶段自动化无 pip 第三方运行依赖。 |
| C/C++、Make、CMake、Ninja | MSYS2 GCC/G++ 16.2.0，GNU Make 4.4.1，CMake 4.5.1，Ninja 1.13.2。CMake+Ninja 已真实编译并执行 C/C++ 联合程序。 |
| RISC-V GNU | xPack 15.2.0-1，GCC 15.2.0 / GNU Binutils 2.45，RV32 Multilib，包含 as、ld、objcopy、objdump、readelf。 |
| Verilator | 5.054，MSYS2 UCRT64，C++ 驱动、断言、覆盖率和 VCD 流程已执行。 |
| Icarus、Yosys、Z3、DTC | Icarus 13.0 运行了同一计数器测试，Yosys 0.66 用基础 Verilog 完成组合逻辑综合，Z3 4.16.0 完成 SMT 反证，DTC 1.8.1 完成 DTS/DTB 往返。 |
| Vivado / XSIM | `D:\Vivado\2025.2\2025.2\Vivado\bin`。Vivado 2025.2 build 6299465，XSIM 2025.2。批处理枚举 578 个 part，包含 Zynq-7000 候选 `xc7z020clg400-2`。仿真、综合、Implementation 均成功。Tcl 运行日志记录授权请求成功。 |
| Vitis | `D:\Vivado\2025.2\2025.2\Vitis\bin\vitis.bat --version` 报告 2025.2 build 6295257，同时启动包装命令退出 1 并打印路径提示。Vitis 项目编译和 IDE 功能为 `NOT_VERIFIED`。 |
| SoftFloat / TestFloat | 上游 Release 3e，使用项目内 Win64 MinGW 构建。SoftFloat 单独使用 `RISCV` specialization。 |
| Spike | 上游提交与 SoftFloat 子模块见工具锁。Windows MSYS 宿主适配使用同名类型冲突修复，保留参考模型指令语义。运行验收见环境验证报告。 |
| 其他 | 初检 PATH 无 Clang、MSVC、GTKWave、Cocotb、SymbiYosys、QEMU。本阶段以已验证 GCC、VCD 文件和 Z3 提供所需能力。其他工具为 `DEFERRED`。 |

可审计日志集中在 `v1/artifacts/environment`。MSYS2 与 xPack 发布包以及版本锁见 [TOOLCHAIN_LOCK](../../env/TOOLCHAIN_LOCK.json)。
