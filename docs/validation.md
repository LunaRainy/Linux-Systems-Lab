# 实测验证记录

仅记录实际执行结果；数量审计不能替代运行和教学审查。学生初始骨架的验收失败应单独记录。

## 环境

2026-11-29，WSL2 Ubuntu 22.04.5 x86-64，Linux 5.15.167.4；GCC 11.4，CMake 3.22.1，Python 3.10.12，GDB 12.1，Valgrind 3.18；12逻辑 CPU，约7.6 GiB RAM。原生 Windows 仅用于编辑及 Git。

## 待执行

- Stage A: 示例、骨架、工具、独立构建、负向验收。
- Stage B–F: 每阶段验证及全部示例。
- Stage G: 50实验、300有效测试、知识题、故障库与全部独立构建审查。
- GCC/Clang、ASan/UBSan、TSan、Valgrind、覆盖率及 Markdown lint。

Clang、perf 和 Python coverage 当前不在 WSL 环境中。不能声称相关检查已经通过。Taskd 尚为学生骨架时不运行或伪造吞吐量和30分钟稳定性结论。
