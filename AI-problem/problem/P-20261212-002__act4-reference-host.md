# P-20261212-002 · ACT4 参考宿主和 DUT 配置

- 工程版本为 LLJYD v1，Stage 01。状态 OPEN。
- ACT4 已获取至项目本机路径，源提交为 `0c9b3c90f4b0e0bd4c9c86bfb86422cdb3779fa2`。README 的参考模型兼容版本为 Sail 0.17.1。该版的 upstream assets 提供 Linux x86-64/aarch64 和 macOS arm64 发布包。
- Windows 本轮验证可执行 Spike。ACT4 的正式期望值生成需要 Sail、UDB 和相匹配的 DUT 配置。当前 WSL 等待重启，未来平台内存地图和中断接口未确定。
- 可在 WSL 可用后先验证 ACT4 示例的参考生成流程，随后补齐 LLJYD 的 `test_config.yaml`、Sail/UDB 参数、链接布局、测试退出及中断宏。Spike 运行的 RISC-V ISA 单元样例作为独立参考证据。
