# AI 交互索引

| 来源 | 版本和阶段 | 范围 | 记录 | 状态 |
|---|---|---|---|---|
| 用户与 Codex | v1 / Stage 01 | 工作区批准、执行范围及 WSL 授权摘要 | [会话记录](stage01-session.md) | PARTIAL |
| CLI、EDA、系统工具 | v1 / Stage 01 | 工具输入、判据、执行结果和本地日志索引 | [验证报告](../v1/reports/environment/ENVIRONMENT_VALIDATION.md) | PARTIAL |

仓库公开。只同步经过裁剪的工程事实和证据索引，原始过程日志、诊断环境细节和第三方资源留在本机。会话转录标识未由当前可用来源确认。

## v1 Stage 02 · 2026-12-12

|编号|来源与用途|记录|覆盖|
|---|---|---|---|
|S-20261212-1325-codex-002|用户与 OpenAI Codex，约束及规划|[会话摘要](codex/stage02.md)|PARTIAL|
|T-20261212-002|GitHub、PowerShell、网页、GNU、Python、AMD、Node，验证输入|[工具记录](tool-flow/stage02.md)|PARTIAL|
|ChatGPT 外部会话|来源未指定|[导入状态](../AI-chat-memory/INDEX.md)|BLOCKED|

## v1 Stage 03 · 2026-12-12

|ID|来源|记录|状态及影响|SHA256 UTF-8 LF|
|---|---|---|---|---|
|S-20261212-1757-codex-003|用户与 OpenAI Codex|[授权及过程](codex/stage03.md)|PARTIAL，实施输入|4269569adf9917c9bb110e710fbc113918dad475a42deea9a630210e5ea1b61b|
|T-20261212-003|Git、GitHub、PowerShell、EDA、交叉工具和参考库|[工具流](tool-flow/stage03.md)|PARTIAL，验证输入|42e8cdacc840eea7412f05330079f667f594aeb2fb59afabe6e4f9ca27907b4d|

## v1 Stage 03 专项修订 · 2026-12-12 至 13 日

|ID|来源|记录|状态及影响|SHA256 UTF-8 LF|
|---|---|---|---|---|
|S-20261212-1855-codex-004|用户与 OpenAI Codex|[指令和结果](codex/stage03-revision.md)|PARTIAL，实施输入|e0f543e92fae5b888b314c9742130677c9a343a3fcaca9a282f4e6699d77cbbf|
|T-20261213-004|PowerShell、EDA、参考库、Git、GitHub|[工具流](tool-flow/stage03-revision.md)|PARTIAL，验证输入|466655402990d2b854413a1950028ffc5013d975f3ec73aff170912ac349004f|
