# Taskd：Linux高并发任务处理服务工程骨架

这是学习者的综合工程。Codex完整提供严格配置解析、日志辅助、协议客户端、基准驱动与验收框架；C语言事件循环、增量协议解析器、线程池、任务执行和生命周期核心均保留TODO。当前合法配置的服务启动明确退出77，不打印虚假READY。辅助测试通过不能说明服务已经实现。

```bash
make capstone
./build/debug/bin/taskd --check-config capstone/config.ini
./build/debug/bin/taskd --config capstone/config.ini
python3 capstone/tools/taskctl.py ping
python3 capstone/tools/taskctl.py echo 'hello'
python3 capstone/tools/taskctl.py count 'hello world'
python3 capstone/tools/taskctl.py hash 'hello'
python3 capstone/tools/taskctl.py stats
python3 capstone/tools/taskctl.py --payload-hex 610062 echo
make test-capstone
```

客户端默认127.0.0.1:9090，`--port`与`--timeout`放在命令前。Echo输出原始字节，无附加换行；其他命令附加换行。客户端按已知操作独立验证结果，错误响应或截断返回非零，不把连接成功当任务成功。`capstone/taskctl`为同一Python工具的Bash入口，可用`bash capstone/taskctl ping`，不需要安装Python依赖。

先读[协议](protocol.md)、[架构与所有权](design.md)、[测试及环境边界](testing.md)，再从Lab46逐步实现。配置辅助API见include/taskd/config.h；核心模块接口见include/taskd/core.h。接口声明和错误约定已存在，不返回未初始化结果。

## 配置合同

INI仅支持可选的单个`[server]`节、`key=value`和独立`#`/`;`注释；空文件使用默认值。未知节/键、重复项、负数、溢出、尾部垃圾、NUL、超过511字节的行或超过64KiB的文件明确失败。解析失败不改变调用者已有配置。

| 项 | 默认 | 合法范围 |
|---|---:|---|
| host | 127.0.0.1 | 仅127.0.0.1 |
| port | 9090 | 0–65535，0供隔离测试分配端口 |
| workers | 4 | 1–32 |
| max_connections | 128 | 1–1024 |
| queue_capacity | 128 | 1–4096 |
| max_frame | 65536 | 1024–65536（帧体总长；下限可容纳STATS） |
| recv_limit/send_limit | 262144 | 至少max_frame+4且不超过1048576 |
| idle_timeout_ms | 60000 | 10–3600000 |
| task_timeout_ms | 5000 | 10–600000 |
| shutdown_grace_ms | 5000 | 10–60000 |

另校验`max_connections*(recv_limit+send_limit)≤512MiB`，防止配置意外给出无界缓冲预算。该预算是配置上界，不是实际RSS测量；默认性能参考仍为128连接下峰值RSS≤256MiB。命令行`--port N`仅覆盖端口，其余设置由INI管理。`--check-config FILE`输出实际规范化JSON，未运行核心服务。

日志辅助`taskd_log`将控制字符替换为点，限制消息4096字节并对调用者的流加锁，不转移FILE所有权；错误返回-1。它不是异步信号安全函数，不可从C信号处理函数调用。stdout只用于READY和明确CLI结果，运行日志到stderr。

参考：[Linux socket(7)](https://man7.org/linux/man-pages/man7/socket.7.html)、[epoll(7)](https://man7.org/linux/man-pages/man7/epoll.7.html)、[pthread_create(3)](https://man7.org/linux/man-pages/man3/pthread_create.3.html)。对应`man 7 socket`、`man 7 epoll`、`man 3 pthread_create`。epoll/eventfd/signalfd为Linux接口，不是ISO C或所有POSIX系统的保证。
