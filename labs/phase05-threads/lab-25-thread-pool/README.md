# Lab 25：实现通用线程池

把有界队列、任务所有权和固定工作线程组合成可复用模块，定义拒绝、排空及丢弃策略并验证每个接受任务的去向。

前置实验：23, 24；仅为知识依赖，当前实验可独立构建。先读[原理](THEORY.md)和[任务](TASK.md)，按需展开[提示](HINTS.md)，再进行[调试](DEBUGGING.md)、[知识检查](REVIEW.md)并自己填写[报告](report.md)。

```bash
make build LAB=25
./build/debug/bin/example25
make test LAB=25
```

## 最小示例

[完整源码](../../../examples/lab25.c)：

```bash
mkdir -p build/manual
gcc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic -Wshadow -Wformat=2 -g3 -O0 examples/lab25.c -pthread -o build/manual/example25
./build/manual/example25
```

预期包含`example25: owned task=42`并退出0。示例只有一个顺序调用的任务描述符，展示run与dispose配对、释放后不再访问；不含线程池、队列或关闭实现。把回调改为失败返回，观察清理仍须执行。在线程池中所有权转移必须发生在提交成功点，不能照搬为无条件释放调用者的任务。

## 验证与完成条件

7个命名自动验收测试使用独立预期、唯一ID或API状态探针；每个子进程有超时。初始核心明确返回77，严格验收必须失败；示例和骨架基础设施通过不代表学生完成。Linux/WSL2普通用户可运行，不使用公网服务。TSan可能受到虚拟地址布局限制，须保留真实诊断。

完成标准：全部适用测试及资源审查通过、所有线程正常回收、知识检查和阶段调试由学习者确认、报告独立填写。性能和工具未测项要明确记录，不能凭一次正确计数推断无竞争。文件持久化/网络协议测试不适用本实验。
