# 调试与证据

先从tests/acceptance.py选一个失败输入，记录期望和实际状态。使用GDB观察对象在分配、扩容、释放前后的地址和长度，或用 `make asan LAB=26` 检查边界与生命周期。不能把没有崩溃当成没有未定义行为。

```bash
make build LAB=26
gdb --args ./build/debug/bin/lab26
```

将参数改为TASK中的最小复现，使用break、watch、bt及info proc mappings获取证据。记录现象、假设、支持/反对证据、根因和修复后验收，禁止只写“已修复”。阶段独立故障见../DEBUGGING.md。
