# 实测验证记录

仅记录实际执行结果；数量审计不能替代运行和教学审查。学生初始骨架的验收失败应单独记录。

## 环境

2026-11-29，WSL2 Ubuntu 22.04.5 x86-64，Linux 5.15.167.4；GCC 11.4，CMake 3.22.1，Python 3.10.12，GDB 12.1，Valgrind 3.18；12逻辑 CPU，约7.6 GiB RAM。原生 Windows 仅用于编辑及 Git。

## Stage A 实际结果

- `make verify PHASE=01`：14/14 CTest 基础设施检查通过（5示例、5骨架、公共故障注入、线程生命周期、Python工具、元数据）。
- Python infrastructure：129项独立测试通过；其中78项验证进度工具。tools 的 coverage.py 7.6.12 分支插桩报告总覆盖约98%，详见后续最终重测；没有将测试通过视为学生知识掌握。
- `common/fault.c` 和线程基础设施的 ASan/UBSan 初次执行通过；不是全课程 sanitizer 验证。
- 5个实验34个验收方法已交付。初始骨架仍退出77，学生验收必须失败。
- Markdownlint 0.17.2 初次基础文档检查通过；新增实验文档待重测。

## 待执行

- Stage A: 示例、骨架、工具、独立构建、负向验收。
- Stage B–F: 每阶段验证及全部示例。
- Stage G: 50实验、300有效测试、知识题、故障库与全部独立构建审查。
- GCC/Clang、ASan/UBSan、TSan、Valgrind、覆盖率及 Markdown lint。

Clang、perf 和 Python coverage 当前不在 WSL 环境中。不能声称相关检查已经通过。Taskd 尚为学生骨架时不运行或伪造吞吐量和30分钟稳定性结论。
