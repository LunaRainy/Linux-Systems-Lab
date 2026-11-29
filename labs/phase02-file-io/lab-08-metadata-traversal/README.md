# Lab 08：文件元数据与目录遍历

前置实验：06；知识依赖不阻止独立构建。目标、接口、返回值和资源政策见 [TASK](TASK.md)，系统行为见 [THEORY](THEORY.md)。

```bash
make build LAB=08
./build/debug/bin/example08
make test LAB=08
```

初始骨架退出77，验收必须失败。每项测试使用独立预期；通过基础设施检查不代表完成。先独立实现，再按需展开HINTS，完成DEBUGGING和REVIEW后自行填写report.md。

## 最小示例

[完整源文件](../../../examples/lab08.c) 只观察单个机制，不实现本实验核心。

```bash
mkdir -p build/manual
gcc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab08.c -o build/manual/example08
./build/manual/example08
```

预期成功退出0，并输出 `example08:` 开头的观察结果。打印单个临时普通文件lstat的size与blocks，说明逻辑大小与分配空间的不同，不实现递归。 动态分配空间不能写死。尝试修改示例中的输入字节并预测变化，再运行验证。

## 完成条件

全部适用验收通过、独立审查错误处理及资源释放、显式完成知识检查和调试任务、填写自己的报告。性能及故障注入的未测项目必须记为未测；不能以程序未崩溃替代正确性。
