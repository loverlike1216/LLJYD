# P-20261212-009 · 频率、资源与总时间

LLJYD v1 / Stage 02 / 2026-12-12 / Codex / OPEN
Decision Status = CONDITIONAL

**待评审**　是否接受 Z 仅作筛查、正式 part 到手后重建预算？

**仓库事实与证据**　起点 main 6b1ae90，审计与探针 0aef5d6，无正式 DUT。[技术依据](../../v1/docs/planning/PERFORMANCE_TARGETS.md)、[基线](../../v1/reports/planning/BASELINE_AUDIT.md)。R07 有双严格条件。现有约束和零错误路由只对应独立计数器，Z 有 53200 LUT、140 RAMB36。

**建议与理由**　先守正确性，200 MHz 作工程首关，210–250 扫描，全核暂限 32k LUT/60k FF/70 BRAM/80 DSP。

**候选、取舍与回退**　拒绝单看 MHz 或以 OOC 值对外承诺。允许牺牲无收益并行度，正式板按壳重分预算。

**影响模块与风险**　全核、外壳和 XDC。风险为拥塞、CDC 与时钟分配。

**约束及所需验证**　不破坏官方输入、同核条件、架构正确性或 v1 边界。对应 [POC](../../v1/docs/planning/STAGE03_POC_PLAN.md) 01–08，布局后时序、资源和按有效频率重算时间，正式指标重测。

**权限**　User Approval Required = YES。当前仅作比较和交接。用户批准后方可做相关实验，正式采纳须结合证据 REVALIDATE_DECISION。未取得外部 ChatGPT 决议。哈希登记在[问题清单](../../shared/PLANNING_PROBLEMS.md)。
