# 从九个参考程序判断风险

测量来自本机 [静态数据及每个 ELF 的 SHA256](WORKLOAD_STATIC.json)。输入为 v1.1.2743，xPack GCC 15.2、-O2、RV32IMAFC_Zicsr_Zifencei、ILP32F、Newlib 与 nosys。构建仍带 HOST_EXAMPLE_CODE 和 USE_CLOCK，系统调用有未实现警告。下表不能代表赛务二进制、动态占比、CPU 周期或排名。

## 精度问题与隔离修正

Stage 01 只要求 ELF 构建。原两个 SP 外层目标使用 USE_FP32，内层 linpack.c、loops.c 编译行缺少该定义。th_cfg.h 在两个精度宏都缺省时选择 FP64。原目录虽名为 SP，实际链接含 inputs_f64.o。上游 Makefile 尝试通过递归 MAKEFLAGS 传递设置，此次内层命令未收到，未定位到具体 make 版本缺陷。不能只检查 ABI 或文件名。

在独立输出目录为两个 SP 目标显式传入 `PRECISION=SP WORKLOAD_DEFINES=-DUSE_FP32`，核对 linpack/ref/inputs_f32.c 和 loops/ref-sp/10k.c 以及两个算法编译行。未改上游源、类型、数据、校验或旧输出。实际产生下列差异。

|算法对象集合|原 F 计算 / 软双四则引用|显式 SP 后|其中融合 / 除或根|
|---|---:|---:|---:|
|Linpack|0 / 76|83 / 0|32 / 5|
|Loops|0 / 301|473 / 0|69 / 41|

将这两份隔离输出用于规划，其余七份取自历史复跑。后续正式构建必须按官方认可的统一选项和每项规定的原始精度，贯穿核验 MITH、算法、输入、库、运行时校验与计时。不得将本次分开链接的组合送评。

## 测量口径与负载假设

`nm` 取 obj/bench 对应对象中 t/T 名，过滤最终 ELF 的 numeric、no-aliases 反汇编。九组均匹配全部定义名。按函数名近似归属，可能受同名局部函数、链接优化影响。B 为六类条件分支及压缩零比较，M 为普通及压缩整浮 Load/Store，F 为浮点非访存指令含移动、比较、转换。分母为匹配的静态指令条数。字节列只计匹配指令。全镜像 size 包含库及常量。局部性与依赖均为待采样假设。

|负载|条数 / 字节|B/M/F %|数据访问、关键依赖与下一步观测|
|---|---:|---|---|
|core|2291 / 6450|9.3/28.8/0|链表追址、矩阵与状态机交织，查 load-use 与预测冲突|
|sha-test|4350 / 14012|0.7/7.3/0|展开轮函数、移位和累加链，查旁路及 I$ 容量拐点|
|cjpeg-rose7-preset|8877 / 23804|8.2/43.5/0|分块变换及熵编码，分离流式读与小表热集，查冲突未命中|
|parser-125k|4424 / 12420|10.0/34.0/0|顺序字符流和数据相关判断，查条件误判、字节扩展和跨行|
|zip-test|11383 / 31926|10.5/36.0/0|滑窗、哈希链与不规则跳转，查 D$ 冲突和阻塞读|
|linear_alg-mid-100x100-sp|1446 / 4246|5.7/32.5/5.7|100² 个 f32 已约 39 KiB，查跨步、FMA 累加相关与装载并行|
|loops-all-mid-10k-sp|5863 / 17366|8.3/37.7/8.1|多循环与数组归约，逐子项查 FPU 等待和访存重叠|
|nnet_test|1605 / 4744|5.7/34.9/0|权重反复访问，32 处软双四则引用，跟踪库内整数乘、规格化和调用返回|
|radix2-big-64k|1308 / 3832|4.7/44.0/0|蝶形跨步和置换，31 处软双引用，查 DDR 等待、缓存组冲突与软件栈|

压缩指令在九组均可见。关闭 C 时连同启动码和库整体重编检查。radix2 的 GNU size 三项为 1,581,424 / 3,580 / 1,716 B，合计 1,586,720 B，尚未算堆栈。候选 140 个 36 Kib BRAM 即使无损装满也仅 645,120 B。该构建不能假定全部片上驻留。优先确认外存、链接布局和运行时高水位。真正热集须按相同入口、迭代和访存地址轨迹重放，区分冷启动、稳定段及库，按 PC/行覆盖 90% 和 99% 的动态访问数报告热集、重用距离、读写比例和 MPKI。

## 复核入口

在根目录 PowerShell 7 执行。新复跑可用 --base 指定对应 SOFTWARE/coremark-build。各次 sp.* 目录相互隔离，优先使用本次命令打印的目录。历史运行目录为 `v1/artifacts/planning/sp.CHuKqQ`，build.log 哈希 `72f0676b8cdac995de4a57ad219b3957fed8aea1796162d2732ba9b0d96df56d`。

```powershell
. ./v1/scripts/activate.ps1
$env:CHERE_INVOKING='1'
$env:MSYSTEM='UCRT64'
$env:TEMP=$env:TMP=Join-Path $env:LLJYD_VERSION_ROOT artifacts/planning
[void][IO.Directory]::CreateDirectory($env:TEMP)
$lines = & "$env:LLJYD_LOCAL/msys64/usr/bin/bash.exe" -lc 'bash v1/scripts/planning/reference_sp.sh'
if ($LASTEXITCODE -or $lines[-1] -ne 'SP_KERNEL_FLAGS_OK') { throw 'SP flags' }
$sp = & "$env:LLJYD_LOCAL/msys64/usr/bin/cygpath.exe" -aw $lines[0]
& "$env:LLJYD_LOCAL/venv/Scripts/python.exe" v1/scripts/planning/profile.py $sp
if ($LASTEXITCODE) { throw 'profile' }
```

同一批 ELF 上两次分析 JSON 字节一致。换环境后路径或生成信息可能改变 ELF 哈希，应重新保存输入清单和差异，不覆盖本轮结果。

第二次从不同目录 sp.MowMgu 重新构建两项并分析全部九项。两次独立构建及同输入复跑得到的 JSON 在本机均为 SHA256 `47fb58602e2efd39665373c399a999aea617afd1203b3753e7c6f1f4259763d6`（本机 UTF-8，CRLF）。规范为 LF 的 Git 内容 SHA256 为 638613f302a2e2026e0686b2bf50e005b54d98cfbf08157d7a26ee7e90e2cb10。这只证明上述静态探针在本环境重复一致。
