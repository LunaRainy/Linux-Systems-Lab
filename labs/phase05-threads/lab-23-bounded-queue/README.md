# Lab 23：条件变量与生产者—消费者模型

设计有界多生产者/多消费者队列，以队列状态为真值，用条件变量等待并在关闭时唤醒全部等待者。

前置实验：22；仅为知识依赖，当前实验可独立构建。先读[原理](THEORY.md)和[任务](TASK.md)，按需展开[提示](HINTS.md)，再进行[调试](DEBUGGING.md)、[知识检查](REVIEW.md)并自己填写[报告](report.md)。

```bash
make build LAB=23
./build/debug/bin/example23
make test LAB=23
```

## 最小示例

[完整源码](../../../examples/lab23.c)：

```bash
mkdir -p build/manual
gcc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab23.c -pthread -o build/manual/example23
./build/manual/example23
```

预期包含`example23: predicate observed`并退出0。单个谓词演示“先signal还是先wait都由受锁保护的ready决定”，不包含环形队列、满队列或多消费者核心。check遇pthread错误立即结束这个最小示例；正常路径join后销毁。尝试让通知线程先运行或让main先获得锁，解释为什么均不丢失事件。

## 验证与完成条件

7个命名自动验收测试使用独立预期、唯一ID或API状态探针；每个子进程有超时。初始核心明确返回77，严格验收必须失败；示例和骨架基础设施通过不代表学生完成。Linux/WSL2普通用户可运行，不使用公网服务。TSan可能受到虚拟地址布局限制，须保留真实诊断。

完成标准：全部适用测试及资源审查通过、所有线程正常回收、知识检查和阶段调试由学习者确认、报告独立填写。性能和工具未测项要明确记录，不能凭一次正确计数推断无竞争。文件持久化/网络协议测试不适用本实验。
