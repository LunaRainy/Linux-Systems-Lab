# Lab 22：竞态条件与互斥锁

比较互斥临界区与C原子操作的正确性证据，在隔离故障程序上观察数据竞争，区分计数正确和程序无竞争。

前置实验：21；仅为知识依赖，当前实验可独立构建。先读[原理](THEORY.md)和[任务](TASK.md)，按需展开[提示](HINTS.md)，再进行[调试](DEBUGGING.md)、[知识检查](REVIEW.md)并自己填写[报告](report.md)。

```bash
make build LAB=22
./build/debug/bin/example22
make test LAB=22
```

## 最小示例

[完整源码](../../../examples/lab22.c)：

```bash
mkdir -p build/manual
gcc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab22.c -pthread -o build/manual/example22
./build/manual/example22
```

预期包含`example22: exchanged=1 value=9`并退出0。示例观察compare-exchange的expected参数语义，没有实现并发计数器。将expected初值改为4，预测交换失败时expected和value分别变成什么，再运行验证。原子操作属于ISO C11/C17内存模型，pthread属于POSIX。

## 验证与完成条件

7个命名自动验收测试使用独立预期、唯一ID或API状态探针；每个子进程有超时。初始核心明确返回77，严格验收必须失败；示例和骨架基础设施通过不代表学生完成。Linux/WSL2普通用户可运行，不使用公网服务。TSan可能受到虚拟地址布局限制，须保留真实诊断。

完成标准：全部适用测试及资源审查通过、所有线程正常回收、知识检查和阶段调试由学习者确认、报告独立填写。性能和工具未测项要明确记录，不能凭一次正确计数推断无竞争。文件持久化/网络协议测试不适用本实验。
