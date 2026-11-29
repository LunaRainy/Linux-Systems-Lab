# Lab 14：实现 Mini Shell

本实验属于 Phase 03。知识前置：12, 13；可独立构建，不链接其他学生实验。

学习顺序：[原理](THEORY.md) → 运行最小示例 → [任务与精确协议](TASK.md) → 学习者实现 → 验收 → [知识检查](REVIEW.md) → [本人报告](report.md)。需要时逐级查看 [提示](HINTS.md)。

```bash
make build LAB=14
./build/debug/bin/example14
make test LAB=14
# 也可独立配置：
cmake -S labs/phase03-process/lab-14-mini-shell -B build/standalone-14 -DCMAKE_BUILD_TYPE=Debug
cmake --build build/standalone-14
ctest --test-dir build/standalone-14 -L infrastructure --output-on-failure
# 最小示例的独立编译与运行：
cc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic examples/lab14.c -o /tmp/lsl-example14
/tmp/lsl-example14
```

最小示例的确定性输出片段为 `duplicate-descriptor`。它仅说明局部机制，未完成目标实验。动态 PID、虚拟地址和调度顺序没有固定值。关键代码与可修改观察项见 THEORY。

未实现骨架明确退出 77；基础设施检查通过表示示例和骨架可用，`make test` 应失败。完成必须通过全部 10 个独立验收、本人完成知识检查/调试任务/报告，且资源回收审查通过。测试具备超时，长时间分析单独执行。工具不得替学习者确认掌握情况。
