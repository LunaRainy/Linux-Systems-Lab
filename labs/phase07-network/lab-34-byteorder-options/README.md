# Lab 34：网络字节序与Socket选项

知识前置：31, 32。本实验独立构建，读 [原理](THEORY.md) 后运行最小示例，再按 [精确任务合同](TASK.md) 实现，必要时逐级查看 [提示](HINTS.md)。

```bash
make build LAB=34
./build/debug/bin/example34
make test LAB=34
cmake -S labs/phase07-network/lab-34-byteorder-options -B build/standalone-34 -DCMAKE_BUILD_TYPE=Debug
cmake --build build/standalone-34
ctest --test-dir build/standalone-34 -L infrastructure --output-on-failure
cc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic examples/lab34.c -o /tmp/lsl-example34
/tmp/lsl-example34
```

示例确定性输出片段：`network-bytes=12 34 56 78`。示例只演示一个局部机制，其关键说明和可修改观察项在THEORY。动态端口、PID和时间没有固定答案。

学生骨架退出77/NOT_IMPLEMENTED，全部7个严格验收应报告未完成。完成标准为全部验收、资源审查、[知识检查](REVIEW.md)、[调试训练](DEBUGGING.md)及本人填写的[报告](report.md)。基础设施通过不能替代核心实现通过。所有网络默认只使用回环，普通测试有超时，进程和Socket在结束时关闭。
