# Lab 21：POSIX 线程基础

用显式生命周期管理多个工作线程，区分 joinable 与 detached，避免参数及返回对象先于线程失效。

前置实验：18；仅为知识依赖，当前实验可独立构建。先读[原理](THEORY.md)和[任务](TASK.md)，按需展开[提示](HINTS.md)，再进行[调试](DEBUGGING.md)、[知识检查](REVIEW.md)并自己填写[报告](report.md)。

```bash
make build LAB=21
./build/debug/bin/example21
make test LAB=21
```

## 最小示例

[完整源码](../../../examples/lab21.c)：

```bash
mkdir -p build/manual
gcc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab21.c -pthread -o build/manual/example21
./build/manual/example21
```

预期包含`example21: joined value=7`并退出0。单个线程借用main栈上的value，join之后才读取；因此没有同时未同步访问。该示例没有任务分发、detach协议或多线程管理方案。把读取移到join之前，先从原理判断是否有数据竞争，不应凭一次输出下结论。

## 验证与完成条件

7个命名自动验收测试使用独立预期、唯一ID或API状态探针；每个子进程有超时。初始核心明确返回77，严格验收必须失败；示例和骨架基础设施通过不代表学生完成。Linux/WSL2普通用户可运行，不使用公网服务。TSan可能受到虚拟地址布局限制，须保留真实诊断。

完成标准：全部适用测试及资源审查通过、所有线程正常回收、知识检查和阶段调试由学习者确认、报告独立填写。性能和工具未测项要明确记录，不能凭一次正确计数推断无竞争。文件持久化/网络协议测试不适用本实验。
