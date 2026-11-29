# Lab 10：可靠文件更新与持久化

前置实验：07, 08；知识依赖不阻止独立构建。目标、接口、返回值和资源政策见 [TASK](TASK.md)，系统行为见 [THEORY](THEORY.md)。

```bash
make build LAB=10
./build/debug/bin/example10
make test LAB=10
```

初始骨架退出77，验收必须失败。每项测试使用独立预期；通过基础设施检查不代表完成。先独立实现，再按需展开HINTS，完成DEBUGGING和REVIEW后自行填写report.md。

## 最小示例

[完整源文件](../../../examples/lab10.c) 只观察单个机制，不实现本实验核心。

```bash
mkdir -p build/manual
gcc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab10.c -o build/manual/example10
./build/manual/example10
```

预期成功退出0，并输出 `example10:` 开头的观察结果。同目录rename将old名字替换为new，展示名字原子切换；完整同步与恢复策略由学习者实现。 动态分配空间不能写死。尝试修改示例中的输入字节并预测变化，再运行验证。

## 完成条件

全部适用验收通过、独立审查错误处理及资源释放、显式完成知识检查和调试任务、填写自己的报告。性能及故障注入的未测项目必须记为未测；不能以程序未崩溃替代正确性。
