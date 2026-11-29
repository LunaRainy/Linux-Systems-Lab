# Lab 29：简易内存分配器

前置实验：27, 28。知识依赖不阻止独立构建；核心由学习者完成，初始退出77，不作为通过。

```bash
make build LAB=29
./build/debug/bin/example29
make test LAB=29
```

先读THEORY与TASK，按需展开HINTS；完成DEBUGGING、REVIEW后自行填写report.md。全部适用测试通过并经学习者确认知识检查、调试与报告才能完成；工具不代写学习结论。

## 最小示例

[完整源码](../../../examples/lab29.c) 观察一个机制，不实现目标工具。运行成功退出0且输出 `example29:`；地址、分配布局与时间的具体数值不是固定结果。

```bash
mkdir -p build/manual
cc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab29.c -o build/manual/example29
./build/manual/example29
```

修改示例中的对象大小或初始值，预测哪些不变量保持，再实际验证。内存工具有独立生命周期，不能把示例的有限演示当成完整的分配/并发实现。
