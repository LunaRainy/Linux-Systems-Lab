# Lab 31：TCP Echo Server

知识前置：07, 12, 19。本实验独立构建，读 [原理](THEORY.md) 后运行最小示例，再按 [精确任务合同](TASK.md) 实现，必要时逐级查看 [提示](HINTS.md)。

```bash
make build LAB=31
./build/debug/bin/example31
make test LAB=31
cmake -S labs/phase07-network/lab-31-tcp-echo -B build/standalone-31 -DCMAKE_BUILD_TYPE=Debug
cmake --build build/standalone-31
ctest --test-dir build/standalone-31 -L infrastructure --output-on-failure
cc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic examples/lab31.c -o /tmp/lsl-example31
/tmp/lsl-example31
```

示例确定性输出片段：`loopback-bound`。示例只演示一个局部机制，其关键说明和可修改观察项在THEORY。动态端口、PID和时间没有固定答案。

学生骨架退出77/NOT_IMPLEMENTED，全部7个严格验收应报告未完成。完成标准为全部验收、资源审查、[知识检查](REVIEW.md)、[调试训练](DEBUGGING.md)及本人填写的[报告](report.md)。基础设施通过不能替代核心实现通过。所有网络默认只使用回环，普通测试有超时，进程和Socket在结束时关闭。
