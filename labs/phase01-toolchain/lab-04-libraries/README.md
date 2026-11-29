# Lab 04：静态库与动态库

同一公开接口分别打包为静态库与共享库，观察链接依赖和运行时查找边界，再用独立 dlopen 示例探索显式加载。

前置知识：Lab 03。前置关系仅说明学习顺序，不阻止独立构建。本实验核心实现由学习者完成，初始程序明确返回 77；基础设施示例通过不能代表实验验收通过。

## 开始实验

在仓库根目录执行：

```bash
make info LAB=04
make build LAB=04
make run LAB=04
make test LAB=04
```

先读 [原理](THEORY.md) 和 [任务合同](TASK.md)，从 src/main.c 与 include/ 开始。卡住时按需展开 [三级提示](HINTS.md)。使用 [调试训练](DEBUGGING.md)、回答 [知识检查](REVIEW.md)，独立填写 [实验报告](report.md)。

## 最小示例

完整源码：[examples/lab04.c](../../../examples/lab04.c)。可通过 `make build LAB=04` 后运行 `build/debug/bin/example04`，也可独立编译：

```bash
mkdir -p build/manual
gcc -std=c17 -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab04.c -o build/manual/example04 -ldl
build/manual/example04
```

示例加载 glibc 环境的 libm.so.6 并解析 cos，正常输出 dynamic cos(0)=1。句柄在最后一次函数调用后关闭。把符号名改成不存在的名字，观察错误路径；把库路径改成临时不存在路径，区分加载失败和符号查找失败。编译时需要 -ldl；该 soname 是目标 Linux/glibc 环境约定，不是 ISO C 的跨平台保证。

## 验证边界

tests/acceptance.py 提供 7 个命名验收测试，测试使用独立预期和临时目录，所有子进程有超时。未实现不是成功或 skip，验收会明确失败。编译环境要求 Linux x86-64、GCC/Clang、Python 3.10+ 与 CMake 3.22+；WSL2 可用，无需 root。完整完成条件为适用测试通过、错误处理及资源生命周期审查完成、知识检查/调试任务由学习者确认、报告已独立填写。
