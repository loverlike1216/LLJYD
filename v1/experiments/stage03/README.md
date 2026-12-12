# LLJYD v1 独立原型实验

运行范围限于 [Stage 03 合同](../../docs/planning/STAGE03_POC_PLAN.md)。没有正式核、正式板级工程或特定竞赛器件承诺。每个 poc-NN 的 run.ps1 从目录名确定编号，调用共享 runner。保留不同变体的独立结果目录。POC-07 复用 03 的 RTL 和 SoftFloat 参考源，无跨实验产物依赖。

## Stage 03 专项修订

以 a00cf59 保留首次实验及脚本。当前脚本在 v1/artifacts/stage03/r1 运行，派生表在 v1/reports/stage03/revision。两轮目录独立。维持 5 ns 主约束、0.4 ns 输入输出预算，统一 OOC 壳每个输入在 launch 前加一个恒等 LUT1，独立核计额外 196 LUT。所有变体都统计壳开销。该延时只针对 OOC 输入的保持违例，真实顶层时钟、引脚和板级路径仍须复核。01–07 按独立时钟在同一项目并列，08 双时钟单独实现。Default 为默认布局布线，Explore 含布局、物理优化和布线 Explore。两种实现从同一优化网表出发。不得把实现进程退出码当作时序通过。

在空的 r1 目录运行 replay.ps1。实现可分组执行 implement.ps1 -Poc 2,1,3，其他编号由同一入口支持。不同策略的时钟扫描仅重算已布线 DCP。closure/build.py 的 emit 将相同验证过的源按路径切分生成补充实验，closure/sim.py 使用主回归逐字节相同的三种子二进制和额外浮点输入，impl 运行两种实现。深流水对照的 9 拍不满足融合 6 拍的合同。额外 links 测试借用已有源码并改模块名，只用于独立协议联测。

## 在已完成 Stage 01 的工程根目录用 PowerShell 7 复跑

```powershell
. ./v1/scripts/activate.ps1
$base = "$env:LLJYD_VERSION_ROOT/experiments/stage03"
$art = "$env:LLJYD_VERSION_ROOT/artifacts/stage03/r1"
$py = "$env:LLJYD_LOCAL/venv/Scripts/python.exe"
[IO.Directory]::CreateDirectory($art)
$env:TMP = $env:TEMP = $art
$env:PYTHONUTF8 = '1'
$env:MSYSTEM = 'UCRT64'
$env:CHERE_INVOKING = '1'
& "$base/poc-04/run.ps1" -Variant 0,1 -Seed 20304 -Mode sim
if ($LASTEXITCODE) { throw 'sim' }
& "$base/poc-08/run.ps1" -Mode route -Part xc7z020clg400-2 -PeriodNs 5 -Variant 0
if ($LASTEXITCODE) { throw 'implementation' }
```

- `-Mode vectors` 仅生成，`sim` 做 lint、构建、故障注入、正常及压力仿真和 XSIM，`route` 启动 Vivado 独立 OOC，`all` 为二者。`-Count` 是调试缩量，验收必须为 0。默认 seed=20300+编号。脚本失败向外抛出，布线完成和时序合格分别判定。
- 完整三种子执行 `& $py -B "$base/regression.py" 1 2 3 4 5 6 7 8`。首轮每变体编译并交叉仿真，另两轮核对同一版本源摘要后复用刚生成的执行文件，重新生成输入并运行两种 ready 模式。单台机建议按序执行。输出目录为本机时间戳。`inputs.json`、`commands.json`、`vectors.sha256`、`transactions.csv`、`sample.vcd` 和各 log 可追溯至每次运行。CSV 采样每组前 64 个实际结果和事件，全量在逐项比较后按组统计。覆盖波形限起始 3001 个仿真刻度。
- 二进制为小端，每组先存无符号 32 位组号和数量，随后每条六个 32 位输入加一个 64 位期望。d 从低字开始。bench 监视握手稳定性。C++ 在边沿前采样，L 为接收至应答握手差，组间清空，周期包含灌入与排空。负例将首个观察值翻转一位，外层同时要求 exit 3 和 MISMATCH。硬件没有答案输入。05 的期望含命中位，只有激励六字在不同变体之间相同。
- 额外交叉入口 `& $py -B "$base/cross.py" testfloat <03主轮ID>`，参数也可为 spike 配 02、atomic 配 06、endian 配 08。需 v0。TestFloat level 1 加慢模型，按 op / rm 分组。额外软件构建从工程根执行 `& "$env:LLJYD_LOCAL/msys64/usr/bin/bash.exe" -lc 'bash v1/experiments/stage03/software.sh'`。临时文件、map、第三方输出和警告日志不入库。
- `shell.sv` 统一寄存边界。`route.tcl` 单独跑各 V，`bank.tcl` 将多个具有独立同周期时钟、端口、边界 FF 的 V 并列在同一颗器件内，按时钟组和层次各自统计。两种方法共享 0.4 ns I/O 预算和 5 ns 主时钟，按同一实验的同一方法配对。并列布局会有资源竞争。08 双时钟只用单独流程，另加载 async.tcl。约束由 Tcl 提供。策略为 Default 与 place/route Explore，首轮本机 02 Explore 另执行 phys_opt_design，详见本机 impl2/route.tcl。布线后改周期仅作 STA。无板级引脚、实测时钟和 bitstream。
- 参数映射、每项结果、运行 ID、批次清单及验证脚本见[报告](../../reports/stage03/STAGE03_HANDOFF.md)。正式评估必须复核时序表、回退和未覆盖项。

## 批量复现和核查

运行 `pwsh -NoProfile -File v1/experiments/stage03/replay.ps1` 前要有完整的 Stage 01 依赖和空的 r1 输出树。脚本保护已有输出，不自动清理。在现有机器上只核对当前修订结果时，执行下列只读原始日志的分析，它们会刷新 reports 下的派生表。

```powershell
& $py -B "$base/collect.py" --verify
if ($LASTEXITCODE) { throw 'evidence' }
& $py -B "$base/compare.py"
if ($LASTEXITCODE) { throw 'pairs' }
& $py -B "$base/audit_extra.py" --verify
if ($LASTEXITCODE) { throw 'extra' }
```

本机按组分批运行并做过失败重试。整合入口只做语法和已有目录保护验证，尚未在第二台机器整轮执行。过往失败输入不会由新一轮自动重造。签核应分别核对版本、源摘要、机型、工具、DCP 以及行为回归。物理实现不保证跨次字节一致。生成脚本会写同名摘要，历史签核以对应 Git 提交为准。

03 的 V10 至 V13 是带公共外壳的限操作选择，可能残留未激活的数据路径。额外 isolate.py 自动从已验证源提取各运算输出的组合逻辑和寄存器，复测各自的物理代价。04 的 guard 和 05 的 wb 单独用 extra.py 运行。批量脚本在本机等价策略下正式运行前请确保有充足的内存和磁盘及合法可用的 Vivado 许可证。Windows 下的 AMD 7 系列器件实现记录见各级报告。
