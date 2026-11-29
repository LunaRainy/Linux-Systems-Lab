# Lab 24：死锁、活锁与并发故障

用可重复的锁等待关系分析死锁，修复为一致锁序并用数据不变量验证，避免把没有卡住误认为逻辑正确。

前置实验：23；仅为知识依赖，当前实验可独立构建。先读[原理](THEORY.md)和[任务](TASK.md)，按需展开[提示](HINTS.md)，再进行[调试](DEBUGGING.md)、[知识检查](REVIEW.md)并自己填写[报告](report.md)。

```bash
make build LAB=24
./build/debug/bin/example24
make test LAB=24
```

## 最小示例

[完整源码](../../../examples/lab24.c)：

```bash
mkdir -p build/manual
gcc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab24.c -pthread -o build/manual/example24
./build/manual/example24
```

预期包含`example24: trylock=busy`并退出0。示例在已持有普通mutex时使用trylock观察EBUSY，没有进入不可终止的lock等待。它不是两账户锁序方案。对比把trylock改为lock的语义风险；不要直接运行无超时的修改版本，先使用隔离故障复现器。

## 验证与完成条件

6个命名自动验收测试使用独立预期、唯一ID或API状态探针；每个子进程有超时。初始核心明确返回77，严格验收必须失败；示例和骨架基础设施通过不代表学生完成。Linux/WSL2普通用户可运行，不使用公网服务。TSan可能受到虚拟地址布局限制，须保留真实诊断。

完成标准：全部适用测试及资源审查通过、所有线程正常回收、知识检查和阶段调试由学习者确认、报告独立填写。性能和工具未测项要明确记录，不能凭一次正确计数推断无竞争。文件持久化/网络协议测试不适用本实验。
