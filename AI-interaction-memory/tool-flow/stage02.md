# T-20261212-002 · 规划证据

LLJYD v1 Stage 02，S-20261212-1325-codex-002，PARTIAL。2026-12-12，验证和决策输入。

1. GitHub 连接器核实公开仓库和 PR #1 的 merged=true。PowerShell 7 复核 README、AGENTS、guide、shared、历史报告与问题，fetch origin main 后由 6b1ae90 建分支。原用户文件未纳入。
2. SHA256 复核历史 18 项。wsl 三项命令失败，系统组件启用。Vitis 2025.2 独立 HLS C 仿真实际编译并返回 0。公开赛题空响应后取得 HTTP 200，与历史哈希一致。见[审计](../../v1/reports/planning/BASELINE_AUDIT.md)。
3. 公开规范、开源核、FPGA 文档和论文的采用范围见[检索表](../../v1/docs/planning/TECHNOLOGY_RESEARCH.md)。GNU objdump/nm/readelf/size 暴露 SP 宏问题。隔离重建两次，核实两层编译和九项静态测量。Python 计分边界和数学预筛见[实测](../../v1/reports/planning/WORKLOAD_ANALYSIS.md)。Git 研究提交 0aef5d6。
4. 方案、验证、问题哈希和 POC 计划写入 1e66cb7。使用本机 Node 24.21 与在忽略目录通过 npm 官方 registry、--ignore-scripts 安装的 mermaid 11.12.2、jsdom 26.1.0（两者 MIT）解析 8 个 Mermaid 块，退出 0。锁与 parse.log 在 `v1/artifacts/planning/diagram-check`，package-lock.json SHA256 `f240b65e6833a13323b6bdafd1f32443fbb208bfa4c086233996d89f563363c2`。只验证语法。工程产物不依赖 Node。
5. Python check.py --local 核对交接、内部链接、表格、问题指纹、版本、数学结果及历史证据。Git 仅对开发分支执行 diff、敏感项和生成物检查、提交、推送和草稿 PR 流程。授权不包含合并。

## Git 核验

Git archive 导出的 775236c 在项目内隔离目录运行 check.py 退出 0。本机 --local 额外核对 18 项旧哈希通过。git diff --check、生成物与敏感项检查通过。仅原有流程图未跟踪。推送开发分支后连接器未返回可确认的创建结果，按 head 查重再由 gh 创建 [PR #2](https://github.com/loverlike1216/LLJYD/pull/2)。连接器复核从 stage02/technical-planning 到 main，初次确认头 775236c、base 6b1ae90，OPEN 且 Draft，未合并。查询时状态检查列表为空，未据此宣称 CI 通过。
