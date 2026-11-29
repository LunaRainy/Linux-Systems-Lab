# Lab 02：C 程序的编译过程

用真实中间产物解释编译和链接边界。实现一个小型双翻译单元程序，并通过 nm/readelf/objdump 检查符号，而不是把编译器当成黑箱。

前置知识：Lab 01。前置关系仅说明学习顺序，不阻止独立构建。本实验核心实现由学习者完成，初始程序明确返回 77；基础设施示例通过不能代表实验验收通过。

## 开始实验

在仓库根目录执行：

```bash
make info LAB=02
make build LAB=02
make run LAB=02
make test LAB=02
```

先读 [原理](THEORY.md) 和 [任务合同](TASK.md)，从 src/main.c 与 include/ 开始。卡住时按需展开 [三级提示](HINTS.md)。使用 [调试训练](DEBUGGING.md)、回答 [知识检查](REVIEW.md)，独立填写 [实验报告](report.md)。

## 最小示例

完整源码：[examples/lab02.c](../../../examples/lab02.c)。可通过 `make build LAB=02` 后运行 `build/debug/bin/example02`，也可独立编译：

```bash
mkdir -p build/manual
gcc -std=c17 -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab02.c -o build/manual/example02
build/manual/example02
```

示例只展示一个宏和文件局部函数，不实现双文件目标程序。`gcc -E examples/lab02.c` 中宏被展开；用 `-DLSL_FACTOR=5` 重新编译后观察结果变化。`nm` 观察 square 时使用 -O0；优化后局部符号可能不存在，输出关系仍须正确。

## 验证边界

tests/acceptance.py 提供 6 个命名验收测试，测试使用独立预期和临时目录，所有子进程有超时。未实现不是成功或 skip，验收会明确失败。编译环境要求 Linux x86-64、GCC/Clang、Python 3.10+ 与 CMake 3.22+；WSL2 可用，无需 root。完整完成条件为适用测试通过、错误处理及资源生命周期审查完成、知识检查/调试任务由学习者确认、报告已独立填写。
