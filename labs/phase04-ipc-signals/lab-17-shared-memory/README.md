# Lab 17：POSIX 共享内存

目标：理解 shm_open、ftruncate、mmap、munmap、shm_unlink、sem_init 的状态变化与资源生命周期。前置知识：12, 16；前置是知识关系，当前实验可独立构建。

先阅读 [原理](THEORY.md)、[输入输出合同](TASK.md)，核心入口是 `src/main.c` 的 TODO；[提示](HINTS.md) 按层级展开，[知识检查](REVIEW.md) 由自己回答。

```bash
make build LAB=17
./build/debug/bin/example17
make run LAB=17
make test LAB=17
```

后两个命令在骨架未实现时失败；77 不代表通过。最小示例也可单独编译：`cc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic examples/lab17.c -pthread -lrt -o /tmp/lsl-example17`，运行 `/tmp/lsl-example17`。预期包含 `shared byte=42`；示例只观察一个机制，不是任务完整答案。

阅读示例内注释，修改其中常量并预测可观察差异；动态PID和地址不采用固定值。普通用户运行，所有测试限时并隔离目录；不修改系统参数。完成后填写 [报告](report.md)，记录实测证据与未验证限制。
