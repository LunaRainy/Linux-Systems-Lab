# Lab 44：并发程序调试

结合GDB线程栈和TSan诊断，按可控同步条件复现竞争、死锁、条件变量错误和线程参数生命周期错误。

前置实验：25, 41，但可独立构建。先读[原理](THEORY.md)和[任务合同](TASK.md)，再按需使用[提示](HINTS.md)、[调试任务](DEBUGGING.md)、[知识检查](REVIEW.md)，最后独立填写[报告](report.md)。

```bash
make build LAB=44
./build/debug/bin/example44
make test LAB=44
make debug LAB=44
```

## 最小示例

[完整源码](../../../examples/lab44.c)，只展示一个机制，不包含目标修复。

```bash
mkdir -p build/manual
gcc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab44.c -pthread -o build/manual/example44
./build/manual/example44
```

正常输出包含`example44: mutex attributes inspected`。示例只检查互斥量属性对象生命周期，不把默认mutex当成可自动检测所有死锁的机制。尝试设置PTHREAD_MUTEX_ERRORCHECK，查手册解释它能诊断和不能诊断什么。

## 完成条件

7个独立命名验收测试检查修复后的行为，初始77应失败；故障库复现成功不是完成记录。每个子进程有超时，临时资源在拥有者范围内清理。普通用户、回环/本地环境，无需系统配置更改。所有适用检测、资源审查、知识检查、调试报告均完成后才由学习者确认完成。工具未运行或受限须明确记录，不能据此假造结果。
