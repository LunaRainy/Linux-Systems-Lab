# Lab 05：ELF 文件与程序加载

分别检查磁盘上的 ELF 文件布局和运行中的虚拟地址空间。实现有边界检查的只读检查器，用程序头解释加载，用节头解释链接与调试视图。

前置知识：Lab 04。前置关系仅说明学习顺序，不阻止独立构建。本实验核心实现由学习者完成，初始程序明确返回 77；基础设施示例通过不能代表实验验收通过。

## 开始实验

在仓库根目录执行：

```bash
make info LAB=05
make build LAB=05
make run LAB=05
make test LAB=05
```

先读 [原理](THEORY.md) 和 [任务合同](TASK.md)，从 src/main.c 与 include/ 开始。卡住时按需展开 [三级提示](HINTS.md)。使用 [调试训练](DEBUGGING.md)、回答 [知识检查](REVIEW.md)，独立填写 [实验报告](report.md)。

## 最小示例

完整源码：[examples/lab05.c](../../../examples/lab05.c)。可通过 `make build LAB=05` 后运行 `build/debug/bin/example05`，也可独立编译：

```bash
mkdir -p build/manual
gcc -std=c17 -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab05.c -o build/manual/example05
build/manual/example05
```

示例只显示 maps 的第一行，不实现 ELF 解析器或目标命令。地址区间和路径每次可能不同，预期仅为首行 mapping sample: 后跟一条真实映射。修改为读取全部行，观察 [stack]、共享库和匿名映射；用 readelf -l 分析同一可执行文件，区分文件段与运行时映射。

## 验证边界

tests/acceptance.py 提供 8 个命名验收测试，测试使用独立预期和临时目录，所有子进程有超时。未实现不是成功或 skip，验收会明确失败。编译环境要求 Linux x86-64、GCC/Clang、Python 3.10+ 与 CMake 3.22+；WSL2 可用，无需 root。完整完成条件为适用测试通过、错误处理及资源生命周期审查完成、知识检查/调试任务由学习者确认、报告已独立填写。
