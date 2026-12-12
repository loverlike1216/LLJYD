# 第三方来源和许可证

实际版本、发布包 SHA-256、源提交和子模块见 [工具锁](../../env/TOOLCHAIN_LOCK.json) 与 [MSYS2 包锁](../../env/msys2-packages.lock)。每个源码包和安装的包保留其原始许可证。

| 工具或资源 | 来源 | 许可证或使用条件 |
|---|---|---|
| PowerShell 7、Git、Python | [PowerShell](https://github.com/PowerShell/PowerShell)、[Git](https://git-scm.com/)、[Python](https://www.python.org/) | MIT、GPL-2.0、PSF。宿主安装复用。 |
| MSYS2、GCC、Binutils、Make | [MSYS2](https://www.msys2.org/)、[GNU](https://www.gnu.org/software/) | MSYS2 工具包按各包所附许可证。GNU GCC/Binutils/Make 以 GPL 为主，GCC 运行库按 GCC Runtime Library Exception 等组件条款。发行包签名由 pacman 验证。 |
| CMake、Ninja | [CMake](https://cmake.org/)、[Ninja](https://ninja-build.org/) | BSD-3-Clause、Apache-2.0。 |
| xPack RISC-V GNU | [xPack 发布页](https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack/releases/tag/v15.2.0-1) | 按发行包内各组件许可，包括 GNU GPL、运行库例外与 Newlib 的组件许可。 |
| Verilator、Icarus、Yosys、Z3、DTC | [Verilator](https://verilator.org/)、[Icarus](https://steveicarus.github.io/iverilog/)、[Yosys](https://github.com/YosysHQ/yosys)、[Z3](https://github.com/Z3Prover/z3)、[DTC](https://git.kernel.org/pub/scm/utils/dtc/dtc.git/) | Verilator LGPL-3.0 或 Artistic-2.0，Icarus GPL-2.0，Yosys ISC，Z3 MIT，DTC GPL-2.0，libfdt 可采用 BSD-2-Clause。具体组件以原项目声明为准。 |
| Vivado、XSIM、Vitis | [AMD Vivado](https://www.amd.com/en/products/software/adaptive-socs-and-fpgas/vivado.html) | AMD 专有许可，复用用户现有安装。公开工程无工具二进制、许可证和私有设备资料。 |
| Spike、riscv-tests | [Spike](https://github.com/riscv-software-src/riscv-isa-sim)、[riscv-tests](https://github.com/riscv-software-src/riscv-tests) | 依上游 BSD 风格 `LICENSE`。Spike 的宿主兼容补丁保留源版权。 |
| Berkeley SoftFloat、TestFloat 3e | [SoftFloat](https://github.com/ucb-bar/berkeley-softfloat-3)、[TestFloat](https://github.com/ucb-bar/berkeley-testfloat-3) | 依上游 BSD-3-Clause 风格 `COPYING.txt`。本工程将其作为验证参考。 |
| RISC-V ACT4 | [riscv-arch-test](https://github.com/riscv/riscv-arch-test) | 源文件分别适用仓库中 Apache/BSD 类许可。规范文档按 CC 使用，具体以文件级声明为准。 |
| RT-Thread Nano 3.1.5 | [RT-Thread Nano tag](https://github.com/RT-Thread/rtthread-nano/tree/v3.1.5) | 发行树根为 Apache-2.0。参考 BSP 厂商外设库以文件头独立条款为准。 |
| CoreMark-Pro v1.1.2743 | [EEMBC 许可](https://github.com/eembc/coremark-pro/blob/v1.1.2743/LICENSE.md) | 依 EEMBC COREMARK-PRO ACCEPTABLE USE AGREEMENT。仅保存构建证据，涉及商业营销中的公开性能结果按 EEMBC 许可处理。 |
