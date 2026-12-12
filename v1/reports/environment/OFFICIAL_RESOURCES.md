# 官方赛题及资源登记

获知时间为 2026-12-12（北京时间）。官方命题页面显示发布时间为 2026-12-11 10:38。来源为 [第十一届集创赛竞业达企业命题](https://univ.ciciec.com/jingyeda.html)。

经过 HTTP 解压的本地 HTML 位于 `v1/env/.local/official-jingyeda.html`。SHA-256 为 `9a7e71ff7f69ff1683ac458749cbaa5aacb33f5c92fd484ec24cdc93681342da`。网页快照保存在本机忽略目录。页面本身未给出可直接下载的赛题数据压缩包、PDF 或文档附件。

| 项目 | 已核对要求或获取状态 |
|---|---|
| 竞赛阶段 | A 组。初赛 37 条基础整数指令与 8 条 M 指令。分赛区增加硬件单精度 F、Zicsr 和异常返回。硬件浮点覆盖动态 `frm` 和 NV、DZ、OF、UF、NX。 |
| 测评流程 | 前两阶段依次完成 Verilator 指令验证与官方 COE 验证，再使用同版模板本地生成 bit 后远程验收。总决赛 RT-Thread、CoreMark-Pro 和 Linux 以实际 FPGA 演示。 |
| 官方平台 | 数字孪生模板、实验箱说明、CPU 接入规范和各阶段测评材料依组委会安排发放。统一 `irom.coe` 和 `dram.coe` 按阶段发放。正式器件、引脚、模板版本和平台工具版本等待官方资料。 |
| RT-Thread | 指定 Nano 3.1.5。上游标签 `v3.1.5`，提交 `9177e3e2f61794205565b2c53b0cb4ed2abcc43b`，头文件内版本宏为 3、1、5。比赛验收包含 UART 控制台及 MSH 的 `version`、`list_thread`。来源 [RT-Thread Nano](https://github.com/RT-Thread/rtthread-nano/tree/v3.1.5)。 |
| CoreMark-Pro | 指定 `v1.1.2743`，上游提交 `edeac7e2e11e601d91728e346c19abe3b68f1cbf`。九项使用 `-c1 -w1`。以赛务统一迭代次数、测量规则和用例为准。来源 [EEMBC CoreMark-Pro](https://github.com/eembc/coremark-pro/tree/v1.1.2743)。 |
| Linux | 附加题与 CoreMark-Pro 须使用同一 CPU 实现，原则上使用同一份经核验的位流。系统版本、启动介质和验收命令待总决赛通知。已登记 [QEMU](https://www.qemu.org/download/)、[OpenSBI](https://github.com/riscv-software-src/opensbi)、[DTC](https://git.kernel.org/pub/scm/utils/dtc/dtc.git/)、[Buildroot](https://buildroot.org/) 和 Linux 目标交叉编译器需求。DTC 已执行设备树往返。其余系统资源本阶段暂缓部署。xPack 已验证的是 bare-metal ELF 工具链。 |

上游 Git 提交标识用于定位源码，网页 SHA-256 用于核对本地下载。官方统一负载的算法、数据和校验规则按赛题保持原样。赛务资料和第三方源码受各自发放条款、许可证和用途限制，项目公开仓库仅保存索引、必要配置和自编测试。

赛题允许 AI 辅助，并要求说明 AI 使用范围，能解释与验证关键实现。后续文档须保留参考来源、移植内容和自主实现的追溯关系。
