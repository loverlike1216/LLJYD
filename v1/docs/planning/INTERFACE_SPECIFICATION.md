# 模块接口草案 · Revision P1

内部均为上升沿单时钟、小端。标量位宽以 bit 计，未定外部引脚不在此定义。`req` 从发起端送出，`rsp` 反向。每个方向 valid 由源产生、ready 由宿产生，只有同拍两者为 1 才传递。等待中 valid 和 payload 稳定，不得用 ready 组合驱动 valid。每笔接收恰有一次应答或显式内部取消确认。外部已握手事务必须收回响应。tag={gen[1:0],slot[1:0]}，深度变化时 slot 宽度按 ceil(log2 N) 至少 1 位。fetch_id 独立，不复用仍在途的 ID。

|接口及方向|最少字段|时序和出错语义|
|---|---|---|
|预测→IF、IF→译码|pc32、pred_pc32、taken1、epoch4、priv2、raw32、is16、fault、tval32|对齐器保留低半字和原 PC。取消等待的请求由入口 skid 接住并排空，epoch 复用前无残留|
|R→各 FU|tag、class4、op8、src[3]×32、imm32、pc32、ilen16 标志、rd5、bank2、rm3|源已锁定，bank=none/x/f，例外码随响应。op 按译码表生成，非法不可别名|
|FU→Q|tag、data32、fflags5、fault、cause6、tval32、next_pc32|故障抑制所有目的和标志。分支重定向另传 valid/tag/target，须比现有 trap 年轻时丢弃|
|R↔Hazard|源最多 3 组 use/bank/index、目的、fu_ready、slots、serial、同拍 C/Q|给 issue_ok、block_reason、每源 RF/slot/C/near 选择，优先 kill，满且同拍 retire 可保守停一拍|
|Q/C→FU、LSU|kill_valid、kill_mask[N]、owner_gen[2×N]、head_permit(tag)、drain_ack|许可只发一次，已发副作用与冲刷互斥。ack 仅表示不会再返回|
|核→翻译|kind4、VA32、size2、priv2、MPRV、SUM、MXR、satp32、tag、allow_ad|输出 PA34、属性、页级、fault/cause/tval。需 A/D 更新可内部重试，不能重复完成|
|LSU→内部物理口|PA34、id4、read/write、size2、wdata32、wstrb4、device、lock、last、aq/rl|byte 地址，size 0/1/2。数据按地址低位移位，读回整字再截扩。设备宽度须与桥匹配。响应 id/rdata32/err2/last，err=OK/访问错/从机错/协议错|
|CSR↔C|addr12、cmd3、rd_en、wr_en、wdata32、priv、old32、illegal、irq_pending32|读改写一次生效，非法不写。中断与同步 cause 用独立 interrupt 位。返回 target32、new_priv、flush|
|SoC→Core|clk、rst_n、reset_pc32、hartid32、time64、msip、mtip、meip、seip|异步信号必须经同步器或握手桥。time 是一致快照。复位解除前 PC 和配置稳定|
|C→监视器|[验证事件](VERIFICATION_PLAN.md)单事件，64 位序号|观测端不得反压正式核。丢事件使验证失败|

## 单元预算

L 为接收 X 请求到结果可用的运算拍数，II 为无阻塞输入间隔。另计 Q 入槽和 C 等待，实际握手时间逐项测量。异常沿上表传递。

|端点|L / II 目标|特别规则|
|---|---|---|
|ALU、Branch|1/1|整数溢出回卷，目标错 trap|
|整数乘、除|3/1、2–34/单在途|除零有定义值，不触发 trap|
|浮点短路、转换、FMA、根除|1–2/1、3/1、6/1、≤32/单在途|按[浮点](FPU_ARCHITECTURE.md)区分数值异常和非法编码|
|LSU|SRAM 读 2–3/2–3，缓存命中 3–4/3–4|初版一笔在途，miss 和写确认可变。未对齐不拆设备访问|
|CSR、retire|串行读改写 1–2 拍另计排空，退休 1/1|按序 trap 或正常退休二选一|
|PTW|两级各一次 PTE 读，加可能的比较更新重试|物理端公平仲裁，错误转换为原请求的访问故障|

```text
拍                 0    1    2    3    4    5
req.valid          1    1    1    0    0    0
req.ready          0    0    1    1    1    1
req.tag            a    a    a    -    -    -
rsp.valid          0    0    0    0    1    1
rsp.ready          1    1    1    1    0    1
rsp.tag            -    -    -    -    a    a
```

复位策略为域内同步释放，异步置位只限同步链和必要控制。所有 valid、授权、busy、保留集清零，缓存有效位清完前禁止接收。跨时钟数据经异步 FIFO 或完整请求应答，禁止逐位打拍多位地址或二进制计数。监测 req 保持、ID 唯一、无孤儿返回、锁无插入及公平性。
