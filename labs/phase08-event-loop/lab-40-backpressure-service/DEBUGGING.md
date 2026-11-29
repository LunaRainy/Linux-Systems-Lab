# 调试任务

先记录一条任务从接收、入队、运行到唯一终态的时间线。用STATS的明确谓词确认worker占用和队列满，再发送过载请求，禁止用sleep推测状态；区分未接受BUSY与已接受TIMEOUT。对慢客户端同时检查应用高水位、内核发送等待和健康连接延迟，结合 `/proc/PID/fd` 及RSS观察资源，未测的数据保持未测。

阶段隔离故障见../debug/README.md。报告分别记录观察、假设、支持/反对证据、根因和修复后验证；不默认公开修复答案。

## Valgrind服务会话

先使用独立Debug构建，在终端A以 `valgrind --leak-check=full --errors-for-leak-kinds=definite --error-exitcode=1 ./build/debug/bin/lab40 --port 0` 配合TASK.md的其余参数启动服务。终端B读取READY中的端口并按该实验协议发送有效请求、关闭客户端，再只向本次服务PID发送SIGTERM；等候Valgrind最终汇总和退出码。没有客户端驱动的自动探针不能覆盖服务生命周期，因此make valgrind明确报告不支持，不把参数帮助退出视为内存验收。
