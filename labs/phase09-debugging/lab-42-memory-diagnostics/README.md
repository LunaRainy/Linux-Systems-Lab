# Lab 42：内存错误检测

结合ASan、UBSan和Valgrind区分边界、生命周期与整数错误，用工具复查修复而非只检查程序不崩溃。

前置实验：27, 41，但可独立构建。先读[原理](THEORY.md)和[任务合同](TASK.md)，再按需使用[提示](HINTS.md)、[调试任务](DEBUGGING.md)、[知识检查](REVIEW.md)，最后独立填写[报告](report.md)。

```bash
make build LAB=42
./build/debug/bin/example42
make test LAB=42
make debug LAB=42
```

## 最小示例

[完整源码](../../../examples/lab42.c)，只展示一个机制，不包含目标修复。

```bash
mkdir -p build/manual
gcc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab42.c -pthread -o build/manual/example42
./build/manual/example42
```

正常输出包含`example42: zero=0`。示例只观察calloc初始化，并在读取后释放，不包含故障目标的完整修复。用Valgrind运行并区分“没有非法访问”和“没有明确丢失”。

## 完成条件

7个独立命名验收测试检查修复后的行为，初始77应失败；故障库复现成功不是完成记录。每个子进程有超时，临时资源在拥有者范围内清理。普通用户、回环/本地环境，无需系统配置更改。所有适用检测、资源审查、知识检查、调试报告均完成后才由学习者确认完成。工具未运行或受限须明确记录，不能据此假造结果。
