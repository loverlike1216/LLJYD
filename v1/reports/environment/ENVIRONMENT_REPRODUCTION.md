# Stage 01 复现指南

在 Windows x86-64 上使用 PowerShell 7、Git、Python 3.10 和用户拥有的 Vivado 2025.2。基线实测为 PowerShell 7.6.9、Git 2.55.0.windows.5 和 Python 3.10.11。测试构建用 NTFS SSD，复现时宜使用简短的本地路径。Git checkout 保留 shell、RTL 和 Tcl 文件的 LF 换行。初次下载取决于 GitHub 和 MSYS2 镜像。

```powershell
pwsh -NoProfile
Set-Location E:\Codex_project\JYD
. .\v1\scripts\activate.ps1 -VivadoBin 'D:\Vivado\2025.2\2025.2\Vivado\bin'
.\v1\scripts\bootstrap.ps1 -BuildJobs 6
.\v1\scripts\check_env.ps1
.\v1\scripts\reproduce.ps1
```

- `bootstrap.ps1` 仅在项目内放置 venv、便携包、上游源码和生成物。校验两个发布包的 SHA-256、所有上游提交与子模块。MSYS2 签名由 pacman 检查。已验证的软件包版本记录在 `msys2-packages.lock`。上游滚动仓库若已更新，默认报告版本偏移并退出。可保留本机 `msys64/var/cache/pacman/pkg` 的原始签名包以还原基线。使用 `-AllowPackageDrift` 属于不同的工具配置，应完整重跑并记录版本。
- 如果需要单独复查，运行 `smoke_test.ps1 -Test ENV-005 -Run image-check`、`-Test ENV-006 -Run fpga-check` 或 `-Test SOFTWARE -Run software-check`。Spike 和转换会自动先执行交叉编译。负例会自动先执行 Verilator 正例。
- `reproduce.ps1` 用新的 `pwsh -NoProfile` 进程运行。每次运行目录独立，`results.json` 记录命令、输入、预期 marker、真实退出码、耗时、结果及日志。汇编输入、FP 定向向量、Verilator 断言和 Tcl 设计均可审计。
- Verilator 5.054 使用 GNU C++17 驱动。GCC 16.2 的 C++20 `std::string` 移动构造链接问题已用独立程序复现。Spike 使用 MSYS GCC GNU++23，保留必要的 POSIX 函数声明。构建需要较多小编译任务，时间随 SSD、空闲内存和防病毒扫描而变化。
- Spike 的 Windows 兼容补丁仅改名以解决 Linux/Windows 宿主类型冲突，工具构建禁用可选 Boost 调试 socket。GCC 16.2 在其 SoftFloat 子模块给出 `maybe-uninitialized` 诊断，编译保留该警告。针对当前 Stage 01 的 RV32 指令和独立的单精度参考验证已经完成。
- `program_image.py input.elf output-prefix` 生成 BIN、逐字节纯文本 HEX、32 位字 MEM、COE 和元数据 JSON。以物理装载地址排序，按小端装字，零填充 BSS 和间隙，区分虚拟入口和物理入口。允许最高 16 MiB 的平坦窗口。比赛的双 COE 地址和格式需按正式模板适配。
- Vivado 参数 `-FpgaPart` 默认为候选 `xc7z020clg400-2`。工程需要本机对应器件支持包与可用许可证。缺少 Vivado 的主机可先运行其余单项。该复现流程可离线完成 Vivado 检查，无需连接板卡。
- `cleanup.ps1 -Run <name> -WhatIf` 预览单次运行的清理范围。去掉 `-WhatIf` 会清理指定的项目内运行目录。
- WSL 2 尚需重启和检验发行版。该 Windows 复现流程独立于 WSL。迁移到 Linux/WSL 时保留来源及提交锁，另记录工具包和可复现配置。
