# 调试任务

在连接注册、关闭、结果入队和loop分发结果处设断点，记录fd、generation与request_id，不依赖fd整数始终代表同一个连接。把旧连接断开后等待BARRIER完成，再核对新连接只收到自己的ID；这种外部压力测试仍须结合所有权审查，不能证明所有复用时序都已覆盖。Timer取消与已排队回调也要记录身份失效时刻。

阶段隔离故障见../debug/README.md。报告分别记录观察、假设、支持/反对证据、根因和修复后验证；不默认公开修复答案。

## Valgrind服务会话

先使用独立Debug构建，在终端A以 `valgrind --leak-check=full --errors-for-leak-kinds=definite --error-exitcode=1 ./build/debug/bin/lab39 --port 0` 配合TASK.md的其余参数启动服务。终端B读取READY中的端口并按该实验协议发送有效请求、关闭客户端，再只向本次服务PID发送SIGTERM；等候Valgrind最终汇总和退出码。没有客户端驱动的自动探针不能覆盖服务生命周期，因此make valgrind明确报告不支持，不把参数帮助退出视为内存验收。
