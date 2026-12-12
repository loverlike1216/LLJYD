# v1 Stage 02 · 输入复核和实测边界

2026-12-12，PowerShell 7.6.9，工作区 `E:\Codex_project\JYD`。GitHub 连接器确认 [PR #1](https://github.com/loverlike1216/LLJYD/pull/1) 已合并至公开仓库 main。`git fetch origin main` 得到 `6b1ae90981f220f2da13f81524342e9effc284df`，与原开发头 79ce1c5 无文件差异。从该合并点新建 `stage02/technical-planning`。工作区原有未跟踪流程图与本机板卡资料不在变更集内。[旧交接](../environment/STAGE01_HANDOFF.md) 中的 OPEN 和等待授权属于历史时点。用户本轮明确启动规划并报告独立验收 ACCEPT WITH LIMITATIONS，未取得独立评审对话原件。

## 可复查的输入

- [运行索引](../environment/RUN_EVIDENCE.json) 的历史验证提交为 `b148bf86af4c0637af7cace1be92a7a0a29eeb67`。按索引目录逐文件执行 Get-FileHash，18/18 一致。[版本锁](../../env/TOOLCHAIN_LOCK.json) 未改动。未重装工具、重跑全部烟测或改写 Stage 01 的结论。
- 以下原始路径相对 `v1/artifacts/planning/`，本机留存。`tools.log` 由加载 activate 后在该目录运行 check_env.ps1 得到。Git 2.55.0.windows.5、Python 3.10.11、GCC/G++ 16.2、Make 4.4.1、Ninja 1.13.2、CMake 4.5.1、Verilator 5.054、Spike 1.1.1-dev、xPack GCC 15.2、XSIM 2025.2 可调用。Vivado 2025.2 6299465 的版本包装器本次打印路径告警且退出 1，XSIM 版本退出 0。保留先前 [实际实现记录](../environment/SIMULATION_REPORT.md)，下次按批处理标记与报告重新判定。SoftFloat/TestFloat 3e 本次核对历史向量，未执行新 DUT。
- 重启时间 13:16:41。Win32_OptionalFeature 对两组件返回 InstallState 1。`wsl-utf8.txt` 记录 wsl --version / --status / --list --verbose 分别退出 1/50/1，提示子系统未安装。当前用户 WSL Appx 和 Lxss 注册项均未查到。系统功能已启用，运行包及实际发行版不可用。保留 P-001，需另行批准系统安装与发行版落盘位置，禁止自动重启。ACT4 锁定 0c9b3c9，README 要 Sail 0.17.1，本机命令未发现。Stage 03 可做 Windows RTL/Spike 验证，Stage 04 认证参考和 Linux 交叉环境另补。
- Vitis 为 HLS 安装。独立本机项目 `probe.tcl` 调用 open_project、set_top、add_files、open_solution、set_part、create_clock、csim_design。执行 `vitis-run.bat --mode hls --tcl --input_file probe.tcl`，2025.2 build 6295257 使用 clang-16 编译 probe.cpp 和 tb.cpp 并链接运行，输入 3/1 的低两位异或应为 0/1，收到 LLJYD_HLS_CSIM_OK、CSim 0 errors、退出 0。路径提示仍存在。`vitis-probe.log` SHA256 `bf2b353ef85096fca588b6e8a2ea53c33039b9c8a09c14a72c66bf87d1ccc992`。只对 HLS C 工程记 SMOKE_TEST_PASSED。未做 HLS 综合、嵌入式 XSA/BSP 工程或板级验证，后者等平台需求。
- [竞业达命题](https://univ.ciciec.com/jingyeda.html) 页面标注 2026-12-11 10:38。初次 PowerShell HTTP 204 空响应已排除，13:27:22 +08:00 curl --compressed 带浏览器 UA 获取 HTTP 200。`official.html` 解压后 SHA256 `9a7e71ff7f69ff1683ac458749cbaa5aacb33f5c92fd484ec24cdc93681342da`，与 Stage 01 文件相同。交叉核对公开正文、链接及站内公开检索，未找到新 COE、接口、器件手册、补充公告或 Linux 包直链。训练工作台、报名发放与群内通知无访问证据，不能据此断言未发放。只公开摘要。

## 规划合同

本轮交付需求追踪、候选与比较、接口、风险、验收及后续实验计划。允许只读证据复核、软件静态分析和小型数值探针。停止条件为文档校验、审查交接与开发分支同步。保留 v1、原比赛负载、既有环境和独立证据。未获批准不启动原型、正式 RTL、Linux 构建、上板或合并。撤回时通过开发分支反向提交本轮变更，保留本机数据及历史。
