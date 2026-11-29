# 调试任务

使用 `strace -f -e trace=select,pselect6,poll,ppoll,recvfrom,sendto,close` 对比两种后端。保持31个连接空闲，只向第32个发送数据，记录实际就绪集合；若服务等待错误的fd，用GDB检查本轮工作集合或revents。半关闭时记录剩余可读数据和HUP标志，避免把通知类型直接等同于连接可释放。

阶段隔离故障见../debug/README.md。报告分别记录观察、假设、支持/反对证据、根因和修复后验证；不默认公开修复答案。

## Valgrind服务会话

先使用独立Debug构建，在终端A以 `valgrind --leak-check=full --errors-for-leak-kinds=definite --error-exitcode=1 ./build/debug/bin/lab36 --port 0` 配合TASK.md的其余参数启动服务。终端B读取READY中的端口并按该实验协议发送有效请求、关闭客户端，再只向本次服务PID发送SIGTERM；等候Valgrind最终汇总和退出码。没有客户端驱动的自动探针不能覆盖服务生命周期，因此make valgrind明确报告不支持，不把参数帮助退出视为内存验收。
