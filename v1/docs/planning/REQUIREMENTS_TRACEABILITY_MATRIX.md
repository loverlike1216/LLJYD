# 赛题追踪矩阵 · LLJYD v1

唯一赛事依据为[竞业达企业命题](https://univ.ciciec.com/jingyeda.html)，页面标注 2026-12-11 10:38，[复查时间、SHA256 与范围](../../reports/planning/BASELINE_AUDIT.md)。定位使用中文章节号及表格行，便于页面改版复查。初 / 分 / 总分别对应初赛、分赛区决赛、全国总决赛。必含提交及计分项，选为附加，荐为建议。状态只说明规则证据，所有 DUT 和上板项均未验收。V 编号见[验证矩阵](VERIFICATION_PLAN.md)。同一行并列条件须全部满足。

|ID|阶段·性质|定位|要求或评分口径|硬件|软件及交付|验证及通过条件|外依赖|状态|
|---|---|---|---|---|---|---|---|---|
|G01|全·必|二、四|仅 A 组，自研 32 位核接指定实验箱及孪生环境|Core、Adapter|资格、构建清单|V12 完整溯源且模板可接|资格、企业资源|CONFIRMED|
|G02|全·必|五①、七|按通知申请工作台、手册、接口、IP、XDC、脚本与数据|壳层|登记版本、授权及哈希|V12 训练与正式资源分库比对|组委会发放|CONFIRMED|
|G03|中期·必|五②|说明架构、真实进展、验证方式和计划|全模块|中期报告|逐条可追到提交、测试或未完成项|统一格式|CONFIRMED|
|G04|初分·必|四、六①②、七|最小 CPU 源 ZIP，Verilator 功能→官方 COE→本地同版模板生成 bit→远程烧录采样|显示、壳、核|封包及回执|V12 同版本按序四关，不依赖平台生成 bit|官方工具和台架|CONFIRMED|
|G05|初分·必|七末|分阶段、分训练/正式计次。结构预检失败及平台故障不扣，真实编译或功能失败计入|实验箱|尝试账本|回执核对每次扣减|平台|CONFIRMED|
|G06|初分·必|七末|文字同时提及次数不限和默认训练 10、正式 2，实际可追加规则未定|实验箱|暂按默认控制|须以当期工作台或书面答复消歧|赛事群|CONFLICTED|
|G07|全·必|八1、2、6|遵守章程须知，至少一名代表同时加入两个通知群，跟踪变更生效时间|—|通知台账|每次冻结前复核官网、公众号与群通知|队员/通知|CONFIRMED|
|G08|全·必|八3–5、7|企业资料归企业，作品归团队，企业有同条件优先购买权，评审方可评审分析使用展示。参考须获授权并标来源，披露 AI 范围|自研边界|论文、PPT、授权表|V12 可解释复现，标注移植、引用、自研及改动，参考不计自主创新|权利人|CONFIRMED|
|P01|初·必|六①首三段|下列 I37 和 M8，小端，x0 恒零|整数核、LSU|汇编逐条表|V01/V07 指令、符号、移位、寄存器、访存跳转正确|测试平台|CONFIRMED|
|P02|初·必|六①检查点|59 个功能检查点含除零、溢出、高半积|乘除、旁路|定向测试|V01/V12 平台 59 全过，独立架构验证另做|官方检查点|CONFIRMED|
|P03|初·必|六①统一 COE|65521 轮 × 64 组，乘除余及有序滚动签名|M、I/D 口|未修改程序及数据|V12 两签名和轮数均正确|统一镜像、真值|CONFIRMED|
|P04|初·必|五③、六①评分|设计文档 20、测评报告 20|核和显示|架构模块、45 指令、用例逐项结果、COE、截图、局限|V12 逐项查源与 LED/数码管截图说明|台架|CONFIRMED|
|P05|初·必|五③、六①评分|视频与 PPT 共 60，时间线性计分，合计 100|显示、计时|开头 1–2 页架构、技术、功能、性能|V12 视频重现实测流程和显示|计分端点未给|CONFIRMED|
|R01|分·必|六②指令|补全 I 含 FENCE，M、F26、六 Zicsr，ECALL/EBREAK 与 MRET|CSR、异常、FPU|陷阱处理程序|V01–04/V07 核对 cause、epc、返回、CSR 副作用|特权环境|CONFIRMED|
|R02|分·必|六②浮点|独立 FPR、fcsr，五舍入及动态 frm，NV/DZ/OF/UF/NX，D 非必需|真实硬件 F|仅测试端可用软参考|V02/V03 位与标志一致，禁主机浮点代算|规则及参考|CONFIRMED|
|R03|分·必|六②第一步|119 点含前段整数及新增系统与浮点|全核|功能集|V12 平台全部通过|官方向量|CONFIRMED|
|R04|分·必|六②第二步|65521 × 32，精确二进制分数点积和幅值归一，融合、乘、根、除、加|FPU、LSU|现场 irom/ dram 两 COE|V12 两签名、轮数、预期浮点状态均一致|分区镜像|CONFIRMED|
|R05|分·必|五④、六②形式|实测按批 2 小时，讲解/问答各 5 分钟。PPT，详设与测评报告均交 Word、PDF|全系统|汇报 15，协作 5|双格式复核、计时演练、每人说明贡献|赛程|CONFIRMED|
|R06|分·荐|五④|封面或目录后 1–2 页集中展示亮点|FPU 等|ISA、结构与实证图|答辩预演可定位每项证据|—|CONFIRMED|
|R07|分·必|六②创新行|10 分认定须 f>200 MHz 且 T<分区创新值。机制 4，实证 6|候选优化|结构/时序图、细节、差异、效果和成本|V11/V12 双严格不等式，等板等负载记录频率并量化收益和代价|分区、板卡|CONFIRMED|
|R08|分·必|六②性能行及表|70 分按上板正确性、基准时间和区内极值，分区总分 100|计时|原始数据与复算|V12 按[公式与七组值](PERFORMANCE_TARGETS.md)核算|基准、同区样本|CONFIRMED|
|N01|总·必|五⑤、六③首段|按批实测 2 小时、讲解/提问各 5 分钟，文档汇报 20、协作 5|系统|PPT、详设 Word/PDF、RT 演示视频|V12 现场展示、问答和个人贡献|赛程|CONFIRMED|
|N02|总·必|六③基础行及 SoC 段|自研 SoC、足够内存、BSP、定时中断、双向 UART，Nano 3.1.5|UART、Timer、RAM|MSH|V09 真板现场或经核验远端，启动交互 5，version 和 list_thread 正确 5|正式台架|CONFIRMED|
|N03|总·必|五⑤、六③九项|硬 F、统一库可软双，不改算法、数据、类型、校验。自定义扩展需说明|核、F、RAM|v1.1.2743 于 Nano 下运行|V10 九项见下表，审计源码、ABI 和库|统一库及包|CONFIRMED|
|N04|总·必|六③计时|一轮每项 -c1 -w1，迭代由赛务给定，同串口逐项输出|计时器、UART|负载、轮数、校验、原始计数、耗时、有效性、吞吐留档|V10 无超时、缺项、时长不足、校验错或计时失效|赛务时限|CONFIRMED|
|N05|总·必|六③性能|每项有效 2，全部有效才按九项时间和排名再得至多 42，性能共 60，基础 95|实板|成绩复算|V10/V12 按极值含并列特例，附加分另列|现场数据|CONFIRMED|
|N06|总·选|六③附加题|Linux 25，合计最高 120。实测开始提出申请，获额外半小时|同一 CPU|启动介质、镜像和交互|V13 真板完成指定加载、执行、交互|版本和命令待发|CONFIRMED|
|N07|总·选|六③一致性|原则同一核验 bit，可换启动介质和镜像。仅板外设或启动电路有必要变化时，赛前双工程核验获准才可第二份 bit|核内配置、RTL、依赖 IP 全同|完整构建证明|V12/V13 核查实际构建、烧录文件、板号、串口。不能证明则无附加分|专家核验|CONFIRMED|
|U01|初分·必|七及五①|实际 part、引脚、模板、复位、总线、存储布局、限制、版本|Adapter|生成清单|拿到正式包再冻结|企业|UNKNOWN|
|U02|总·必|六③计时|频率来源、迭代、时限、最小时长及库版本|Timer|计时端口|官方样例交叉校准|赛务|UNKNOWN|
|U03|总·选|六③附加题|Linux 指定配置、介质、命令、内存和 ABI|MMU、外设|启动链|按正式规则重审|赛务|UNKNOWN|
|E01|总·荐|N02–07 派生|暂按单核 M/S/U、外部可执行 RAM、Sv32 和软浮点用户态规划|MMU、DDR|Linux 与 BSP|POC-06/08 后重审|平台|INFERRED|

## 指令与负载核对表

- I37 分组为 LUI AUIPC，JAL JALR，BEQ BNE BLT BGE BLTU BGEU，LB LH LW LBU LHU，SB SH SW，ADDI SLTI SLTIU XORI ORI ANDI SLLI SRLI SRAI，ADD SUB SLL SLT SLTU XOR SRL SRA OR AND。初赛免 FENCE、ECALL、EBREAK、CSR、F。M8 为 MUL MULH MULHSU MULHU DIV DIVU REM REMU。
- CSR6 为 CSRRW CSRRS CSRRC CSRRWI CSRRSI CSRRCI。F26 是 FLW FSW，FMADD.S FMSUB.S FNMSUB.S FNMADD.S，FADD.S FSUB.S FMUL.S FDIV.S FSQRT.S，FSGNJ.S FSGNJN.S FSGNJX.S，FMIN.S FMAX.S，FCVT.W.S FCVT.WU.S FMV.X.W，FEQ.S FLT.S FLE.S FCLASS.S，FCVT.S.W FCVT.S.WU FMV.W.X。59/119 是点数，未推断逐点编号。
- 下列子项继承 N03/N04 的阶段、性质、硬件、验证和外依赖。名称与类别由六③表确认，校验线索来自 [v1.1.2743 benchmarks](https://github.com/eembc/coremark-pro/tree/v1.1.2743/benchmarks)，仅用于定位，官方签名值仍 UNKNOWN。每项须原校验与赛务验时同时成功。

|ID|类别 / 目标名|校验代码位置及检查内容|
|---|---|---|
|N03a|整数 core|core/core_mith.c 的列表、矩阵、状态 CRC|
|N03b|整数 sha-test|darkmark/sha/shabench.c 逐摘要字|
|N03c|整数 cjpeg-rose7-preset|consumer_v2/cjpeg/bmark_lite.c 压缩图像 CRC|
|N03d|整数 parser-125k|darkmark/parser/parser.c 运行路径比较 parser_result 和 expected_result，检查错误标志及输出，不能只读返回常真的 verify 回调|
|N03e|整数 zip-test|darkmark/zip/zip_darkmark.c 对相应缓冲区算 CRC 与预期比对|
|N03f|单 linear_alg-mid-100x100-sp|fp/linpack/linpack.c 结果准确位数，残差按原编译条件|
|N03g|单 loops-all-mid-10k-sp|fp/loops/loops.c 输出向量与参考的有效位要求|
|N03h|双 nnet_test|fp/nnet/nnet.c 误差数据与原参考门限|
|N03i|双 radix2-big-64k|fp/fft_radix2/fft_radix2.c 平均值与参考精度判定|
