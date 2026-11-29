# Lab 01：开发环境与命令行

把 Shell 传来的参数变成有契约的命令行工具。区分参数、环境、工作目录和标准流，练习让调用者可靠判断成功或失败。

前置知识：C 基础、基本 Shell 操作。前置关系仅说明学习顺序，不阻止独立构建。本实验核心实现由学习者完成，初始程序明确返回 77；基础设施示例通过不能代表实验验收通过。

## 开始实验

在仓库根目录执行：

```bash
make info LAB=01
make build LAB=01
make run LAB=01
make test LAB=01
```

先读 [原理](THEORY.md) 和 [任务合同](TASK.md)，从 src/main.c 与 include/ 开始。卡住时按需展开 [三级提示](HINTS.md)。使用 [调试训练](DEBUGGING.md)、回答 [知识检查](REVIEW.md)，独立填写 [实验报告](report.md)。

## 最小示例

完整源码：[examples/lab01.c](../../../examples/lab01.c)。可通过 `make build LAB=01` 后运行 `build/debug/bin/example01`，也可独立编译：

```bash
mkdir -p build/manual
gcc -std=c17 -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab01.c -o build/manual/example01
build/manual/example01
```

程序只观察 argv 与环境，不实现实验要求的选项解析器。默认运行首行是 arguments=0；environment 的值取决于是否设置 LSL_DEMO。试运行 `LSL_DEMO=sample build/debug/bin/example01 "a b" ""`，观察空参数和带空格参数都保持为一个元素。getenv 的结果是借用指针，不能 free。

## 验证边界

tests/acceptance.py 提供 9 个命名验收测试，测试使用独立预期和临时目录，所有子进程有超时。未实现不是成功或 skip，验收会明确失败。编译环境要求 Linux x86-64、GCC/Clang、Python 3.10+ 与 CMake 3.22+；WSL2 可用，无需 root。完整完成条件为适用测试通过、错误处理及资源生命周期审查完成、知识检查/调试任务由学习者确认、报告已独立填写。
