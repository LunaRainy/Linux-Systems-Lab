# Lab 48：Taskd 调度与线程池

前置知识：23, 25, 46。当前骨架可独立配置和编译，核心保留给学习者；与完整Taskd集成验收分开。

```bash
make build LAB=48
./build/debug/bin/example48
make run LAB=48
make test LAB=48
```

后两个命令初始报告未实现77并失败，不是仓库损坏。阅读THEORY/TASK，再按需展开HINTS；完成REVIEW、DEBUGGING和个人report.md后才确认学习完成。

最小示例：`cc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic examples/lab48.c -pthread -lrt -o /tmp/lsl-example48`，运行该路径预期包含`deadline expired cooperatively`。修改示例常量后先预测再运行；它只展示一个局部机制，不是Taskd完整答案。所有示例检查关键调用，动态时间/PID不固定。

普通用户、回环和独立临时目录，所有测试限时并回收本次资源；Linux专有行为明确标注。框架、原理、测试及示例由AI辅助，核心实现和个人结论未代填。
