# Lab 03：多文件工程与构建系统

建立可增量构建的四源文件工程，观察源码依赖如何变成构建依赖，并在 Debug 和 Release 中验证同一公开行为。

前置知识：Lab 02。前置关系仅说明学习顺序，不阻止独立构建。本实验核心实现由学习者完成，初始程序明确返回 77；基础设施示例通过不能代表实验验收通过。

## 开始实验

在仓库根目录执行：

```bash
make info LAB=03
make build LAB=03
make run LAB=03
make test LAB=03
```

先读 [原理](THEORY.md) 和 [任务合同](TASK.md)，从 src/main.c 与 include/ 开始。卡住时按需展开 [三级提示](HINTS.md)。使用 [调试训练](DEBUGGING.md)、回答 [知识检查](REVIEW.md)，独立填写 [实验报告](report.md)。

## 最小示例

完整源码：[examples/lab03.c](../../../examples/lab03.c)。可通过 `make build LAB=03` 后运行 `build/debug/bin/example03`，也可独立编译：

```bash
mkdir -p build/manual
gcc -std=c17 -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab03.c -o build/manual/example03
build/manual/example03
```

单文件示例展示借用只读结构体指针和模块边界候选，不包含目标程序的解析/算术方案。把 total 移到另一翻译单元时，应引入原型并移除 static；观察漏链接该对象时的错误。示例输出 items=3 total=18。

## 验证边界

tests/acceptance.py 提供 6 个命名验收测试，测试使用独立预期和临时目录，所有子进程有超时。未实现不是成功或 skip，验收会明确失败。编译环境要求 Linux x86-64、GCC/Clang、Python 3.10+ 与 CMake 3.22+；WSL2 可用，无需 root。完整完成条件为适用测试通过、错误处理及资源生命周期审查完成、知识检查/调试任务由学习者确认、报告已独立填写。
