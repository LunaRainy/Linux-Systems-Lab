# Lab 45：性能分析与优化

在保持相同输入和正确性的前提下，分别调查CPU热点、系统调用、分配、锁竞争、局部性与忙等待，用真实重复数据验证优化。

前置实验：09, 30, 44，但可独立构建。先读[原理](THEORY.md)和[任务合同](TASK.md)，再按需使用[提示](HINTS.md)、[调试任务](DEBUGGING.md)、[知识检查](REVIEW.md)，最后独立填写[报告](report.md)。

```bash
make build LAB=45
./build/debug/bin/example45
make test LAB=45
make debug LAB=45
```

## 最小示例

[完整源码](../../../examples/lab45.c)，只展示一个机制，不包含目标修复。

```bash
mkdir -p build/manual
gcc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab45.c -pthread -o build/manual/example45
./build/manual/example45
```

正常输出包含`example45: checksum=`。示例演示真实单调计时与可观察结果，elapsed_ns为动态数据，不能预设具体值。volatile在此仅约束单线程测量，不是并发同步方案。修改循环规模并重复5次，解释为何单次时间不够稳定。

## 完成条件

7个独立命名验收测试检查修复后的行为，初始77应失败；故障库复现成功不是完成记录。每个子进程有超时，临时资源在拥有者范围内清理。普通用户、回环/本地环境，无需系统配置更改。所有适用检测、资源审查、知识检查、调试报告均完成后才由学习者确认完成。工具未运行或受限须明确记录，不能据此假造结果。
