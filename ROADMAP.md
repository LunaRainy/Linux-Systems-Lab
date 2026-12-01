# 实施路线及交接

本表记录课程建设进度，不是个人学习完成记录。原始需求见 docs/requirements.md。

| 阶段 | 工作 | 状态 |
|---|---|---|
| A | 环境检查、协作规则、元数据、构建、测试、进度、CI、Lab 01–05 | 已交付并验证 |
| B | 文件 I/O、进程、IPC；Lab 06–20 | 阶段基础验证通过，学生核心保留 |
| C | 线程、内存；Lab 21–30 | 阶段基础验证通过，学生核心保留 |
| D | 网络、事件循环；Lab 31–40 | 阶段基础验证通过，学生核心保留 |
| E | 调试实验 Lab 41–45、独立故障库 | 已交付；25/25真实故障复现 |
| F | Lab 46–50、Taskd 骨架、客户端和验收 | 已交付；辅助模块验证，核心保留TODO |
| G | 数量审计、独立构建、示例、验收有效性、资料审查 | 本机审查及GitHub Ubuntu/GCC/Clang等8项CI通过；证据见验证记录 |

## 环境实测

2026-11-29：Windows 主机，WSL2 Ubuntu 22.04.5，Linux 5.15.167.4，x86-64；GCC 11.4、CMake 3.22.1、Python 3.10.12、GDB 12.1、Valgrind 3.18、strace；12 逻辑 CPU，可见内存约 7.6 GiB。Clang、perf 当前不在 PATH。仓库初始为空；未修改用户已有项目。不得把 WSL 的性能视为实体机保证。

## 验证与待办

最终实测见 [验证记录](docs/validation.md) 与 docs/evidence。50实验全部独立C17/-Werror构建、100项非空独立检查通过；四种全仓构建完成；Debug/Release/ASan各107检查、TSan八项检查、50项验收合同检查通过。51套严格核心验收按未实现状态失败，个人学习进度保持0/50。

学习者下一步从Lab01开始，独立完成核心、知识检查、调试任务和报告。综合课程验收使用 `make acceptance`，Taskd另提供30分钟长测试与真实性能矩阵；未完成核心时没有运行或编造这些结果。

2026-12-01：用户明确授权上传后，已将全部本地提交推送至[GitHub main](https://github.com/LunaRainy/Linux-Systems-Lab)。原 `xuan511` 地址已由GitHub重定向至 `LunaRainy`，本地origin同步使用新地址。远程CI实际结果及后续修复见[上传验证记录](docs/validation-github.md)。尚未发布版本；本机perf仍未验证。
