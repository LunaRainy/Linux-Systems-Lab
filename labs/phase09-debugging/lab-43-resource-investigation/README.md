# Lab 43：系统调用与资源泄漏

用strace、/proc、ps和lsof追踪同一进程中的资源变化，区分持有、泄漏、阻塞与不必要的高频系统调用。

前置实验：13, 41，但可独立构建。先读[原理](THEORY.md)和[任务合同](TASK.md)，再按需使用[提示](HINTS.md)、[调试任务](DEBUGGING.md)、[知识检查](REVIEW.md)，最后独立填写[报告](report.md)。

```bash
make build LAB=43
./build/debug/bin/example43
make test LAB=43
make debug LAB=43
```

## 最小示例

[完整源码](../../../examples/lab43.c)，只展示一个机制，不包含目标修复。

```bash
mkdir -p build/manual
gcc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab43.c -pthread -o build/manual/example43
./build/manual/example43
```

正常输出包含`example43: owned descriptor acquired`。用strace -e openat,close观察这个单一拥有者的获得/释放，不把打印的fd号当成泄漏证据。该示例不实现同PID会话、子进程回收或批量扫描。

## 完成条件

6个独立命名验收测试检查修复后的行为，初始77应失败；故障库复现成功不是完成记录。每个子进程有超时，临时资源在拥有者范围内清理。普通用户、回环/本地环境，无需系统配置更改。所有适用检测、资源审查、知识检查、调试报告均完成后才由学习者确认完成。工具未运行或受限须明确记录，不能据此假造结果。
