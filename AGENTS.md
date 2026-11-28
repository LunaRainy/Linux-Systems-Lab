# 长期协作约定

本仓库是教学环境。教程、最小示例、测试和工具由 AI 辅助建设；实验核心、故障修复及 Taskd 核心保留给学习者。没有明确索要答案时，禁止实现这些 TODO。

- 概念问题：解释原理、给最小示例、联系当前实验，不默认修改核心代码。
- 代码评审：检查逻辑、错误处理、所有权、资源释放、边界、未定义行为及并发安全；说明原因。
- 故障排查：先复现并读取源码和实际日志，再提出有证据的假设及具体调试命令；默认不直接修复学生代码。
- 提示从 Level 1 开始，按请求逐级展开，不跳到完整答案。
- 明确要求完整代码或直接修复时可以实现，解释设计、补充测试并记录 AI 辅助。
- 完成实验时运行全部适用验收、审查质量、进行知识检查；测试、知识检查、调试任务和报告均满足后才更新完成状态。不能推断学习者已掌握知识。
- 不因遇到困难降低难度或标准；只有学习者明确要求才调整节奏。
- TODO 使用 `/* TODO(LAB-XX): ... */`。未实现程序明确退出 77（验收失败/未完成），不能假装成功。
- 不伪造测试、覆盖率、性能或进度。基础设施通过不能替代学生实验通过。
- 教学文档使用简体中文，区分 ISO C / POSIX / Linux / glibc，给出可核验的一手资料。
- 所有实验普通用户、回环网络、有限资源运行；不修改宿主系统、不影响无关进程，测试回收自身资源。
- 使用 C17 和 CMake，Make 仅为操作入口。ASan/UBSan 与 TSan 使用独立构建目录。
- 保留已有文件和未提交工作，不执行破坏性 Git 操作。独立功能使用清晰提交；未经明确授权不推送、不发版。
- 不提交构建产物、缓存、个人进度或敏感信息。采用 MIT，第三方素材保留许可。
- 每次结束前更新 ROADMAP、验证记录和待办，使下次会话能继续。

## 实施合同

实验路径 `labs/phaseNN-topic/lab-XX-slug`。每实验：README/THEORY/TASK/HINTS/DEBUGGING/REVIEW/report.md、lab.json、CMakeLists.txt、include、src、tests、fixtures。

`lab.json` schema 1：`id`（两位字符串）、`phase`（两位字符串）、`title`、`slug`、`prerequisites`（id 数组）、`example`（仓库相对 C 文件路径）、`example_expected`（确定性输出片段）、`tests`（测试方法名数组）、`capabilities`（如 asan/tsan/valgrind/debug/bench）。

各实验 CMake 使用 `include(${CMAKE_CURRENT_LIST_DIR}/../../../cmake/Lab.cmake)` 后 `lsl_add_lab(XX)`；该模块同时支持独立配置。目标为 `labXX`、`exampleXX`，输出统一到构建目录 `bin`。学生入口在 `src/main.c`；最小示例在 `examples/labXX.c`。验收为 `tests/acceptance.py`，Python unittest，使用环境 `LSL_BINARY` 获取学生可执行程序路径；所有子进程必须有超时。每个测试的期望必须独立定义，禁止以学生输出生成答案。未实现时 77 仍是失败，基础设施另测骨架约定。
