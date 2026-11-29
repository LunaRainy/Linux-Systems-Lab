# 调试任务

用strace -f -e trace=network,epoll_wait,epoll_ctl,read,write,close记录一条分片请求和一个断开连接。先标出实际返回值和所属fd，再提出状态机/所有权假设，用GDB断点或线程栈证伪。不要用延长sleep代替明确同步。

本阶段故障见../debug/README.md。记录观察、假设、证据、根因和修复后验证；不默认公开修复答案。

## Valgrind服务会话

先使用独立Debug构建，在终端A以 `valgrind --leak-check=full --errors-for-leak-kinds=definite --error-exitcode=1 ./build/debug/bin/lab39 --port 0` 配合TASK.md的其余参数启动服务。终端B读取READY中的端口并按该实验协议发送有效请求、关闭客户端，再只向本次服务PID发送SIGTERM；等候Valgrind最终汇总和退出码。没有客户端驱动的自动探针不能覆盖服务生命周期，因此make valgrind明确报告不支持，不把参数帮助退出视为内存验收。
