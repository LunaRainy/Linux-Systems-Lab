# 调试任务

使用 `strace -f -e trace=epoll_wait,epoll_ctl,recvfrom,sendto,close` 观察ET批量帧。若只回复前几帧，先记录handler返回前最后一次recv返回值，验证是否真正到达EAGAIN；对照LT模式作为证据，不能以切换LT替代修复ET任务。记录fd关闭、代际失效与本轮事件数组的先后。

阶段隔离故障见../debug/README.md。报告分别记录观察、假设、支持/反对证据、根因和修复后验证；不默认公开修复答案。

## Valgrind服务会话

先使用独立Debug构建，在终端A以 `valgrind --leak-check=full --errors-for-leak-kinds=definite --error-exitcode=1 ./build/debug/bin/lab37 --port 0` 配合TASK.md的其余参数启动服务。终端B读取READY中的端口并按该实验协议发送有效请求、关闭客户端，再只向本次服务PID发送SIGTERM；等候Valgrind最终汇总和退出码。没有客户端驱动的自动探针不能覆盖服务生命周期，因此make valgrind明确报告不支持，不把参数帮助退出视为内存验收。
