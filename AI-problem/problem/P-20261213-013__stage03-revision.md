---
project_id: LLJYD
problem_id: P-20261213-013
active_version: v1
current_stage: Stage 03
status: OPEN
created_at: 2026-12-13
created_by: Codex
---

# 六拍浮点仍有多级违例，需裁决下一轮验证边界

## 目标与证据

依据 [P-012](../decision/P-20261212-012__stage03-gate.md)完成 f386c3d、143a31b 的独立修订。发射、M8、四槽 B 与 A′ 已有双策略局部 5 ns 路径，四槽时间比几何均值 0.810196。[修订交接](../../v1/reports/stage03/revision/STAGE03_HANDOFF.md) · [四槽数据](../../v1/reports/stage03/revision/DRAIN_PAIRS.csv)

合并浮点首轮 −9.769 ns，转换分级后 −2.295 ns，限幅规格化与分开除根末级 −2.214 ns，分组选择与并行舍入 −1.418 ns，九拍诊断 −1.403 ns。六拍并行版 Default/Explore 的 TNS 为 −149.974/−145.238 ns。除根、转换分离输出分别为 +0.041/+0.077 ns，合并路径仍失败。两套布线网表的 1,448 样本复查均正确。旧相消样本、XSIM 断言失败和修正都保留。[主对照](../../v1/reports/stage03/revision/CHANGE.csv) · [补充切分](../../v1/reports/stage03/revision/CUT_PHYSICAL.csv) · [并行版](../../v1/reports/stage03/revision/PARALLEL_PHYSICAL.csv) · [反例](../../v1/reports/stage03/revision/FAILURES.md)

## 根因和取舍

两策略中分别有 14/16 组被测端点出现负建立裕量。规格化选择最慢路径在 Default 中布线占 80.034%，乘积级同时受到 DSP 级联限制，解包、对阶、相加及末级舍入也有违例。当前局部切分无法在一次舍入与六拍限制内消除全部负值。[端点明细](../../v1/reports/stage03/revision/FPU_PATHS.csv)

1. 继续 Stage 03，验证近相消路径与远对阶路径分工、前导位预测及修正。保留全精度交叉参考，先证明尾数与 sticky 边界。代价为多路选择、面积及等价性验证。
2. 继续 Stage 03，优先评估乘积拆分、指数预计算、除根和转换独立流水的六拍重排。分离输出已有局部证据，仍须重验共享输入、结果仲裁和完整融合。合并布线存在再度失败风险。
3. 待真实 H 与平台条件确认后再裁决物理方向。保留 Z 上的全部失败证据。回退 A′、缩槽或 A 只影响调度和提交，浮点首关仍须独立通过。

## 审查问题与批准边界

请用户或独立评审裁决是否开展上述哪类限定实验，以及是否追加提交窗口中多个真实端点同时返回的验证。仍要求 200 MHz 双策略、210 MHz 探索、融合 L≤6 且 II=1、除根≤32、转换≤3、全部参考零差异、原资源限制、四槽 B 优先、A′ 和所有失败回退。整核精确性、PTW、物理锁、CDC、板卡与九项运行继续受原合同约束。未经用户批准，停在 Stage 03。无独立 ChatGPT 决策回传。
