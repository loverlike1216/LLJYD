# T-20261212-003 · LLJYD v1 / Stage 03

对应[用户授权](../codex/stage03.md)。PARTIAL。2026-12-12，OpenAI Codex 与本机工具。未获得独立外部聊天源或额外 Agent 决策。

1. PowerShell 7 检查现有工作区、分支、规划、问题、锁、阶段报告和哈希。main 为 6b1ae90，Stage 02 基点 c278e4a。用户同意在 v1 建立实验分支。
2. Python 生成向量，Verilator/C++17 与 XSIM 对拍。修复 BEQ 参考、浮点转换、优先级断言、Spike 首次 SC 假设。TestFloat、慢模型、Spike 和 xPack 留本机日志。
3. Vivado 2025.2 跑统一边界、Z、双策略，05 多维数组容量失败后改独立 RAM，08 严重 CDC 后改接收域暂存。重跑后保留建立和保持违例。参考软件在九个目录分别编译并审计。
4. [汇总脚本](../../v1/experiments/stage03/collect.py)、配对、补充实验和独立 CSV 核查形成[验收报告](../../v1/reports/stage03/SIMULATION_REPORT.md)。REVISE，生成 P-012。
5. Git 提交 0ef2b9e、a400d23，推送 codex/stage03-feasibility。GitHub 连接器写入返回 403，CLI 核验无重复后通过已有本机认证创建[草稿 #3](https://github.com/loverlike1216/LLJYD/pull/3)，基于 #2。未合并。后续证据与检查点提交见 Git 历史。记录仅含公开审查所需信息。
