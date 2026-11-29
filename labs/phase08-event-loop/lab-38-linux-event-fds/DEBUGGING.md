# 调试任务

先检查 `/proc/PID/task/TID/status` 的SigBlk，逐线程确认INT/TERM在worker创建前已被屏蔽；再用strace观察signalfd4、timerfd_create、timerfd_settime、eventfd2及8字节read/write。一次eventfd或timerfd读出的累计数可能大于1，分别记录通知次数和业务数量，不把聚合通知误判成丢任务。

阶段隔离故障见../debug/README.md。报告分别记录观察、假设、支持/反对证据、根因和修复后验证；不默认公开修复答案。

## Valgrind服务会话

先使用独立Debug构建，在终端A以 `valgrind --leak-check=full --errors-for-leak-kinds=definite --error-exitcode=1 ./build/debug/bin/lab38 --port 0` 配合TASK.md的其余参数启动服务。终端B读取READY中的端口并按该实验协议发送有效请求、关闭客户端，再只向本次服务PID发送SIGTERM；等候Valgrind最终汇总和退出码。没有客户端驱动的自动探针不能覆盖服务生命周期，因此make valgrind明确报告不支持，不把参数帮助退出视为内存验收。
