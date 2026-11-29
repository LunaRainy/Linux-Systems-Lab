# 调试训练

用 strace -f -e trace=network,close,unlink 检查一次连接和退出。客户端将4字节头拆成1+3字节发送，观察程序是否在错误位置把短读当作EOF。对照 /proc/PID/fd 记录重复连接后的资源基线。

先写现象、假设、证据，再记录根因与修复后验证；不能以增加 sleep 作为同步修复。

## Valgrind服务会话

使用独立Debug构建，在终端A运行 `valgrind --leak-check=full --errors-for-leak-kinds=definite --error-exitcode=1 ./build/debug/bin/lab20 --socket /tmp/lsl20-个人唯一名字.sock --max-clients 8`。从终端B按TASK.md发送带长度的请求并关闭客户端；向本次启动的服务PID发送SIGTERM，等待Valgrind最终汇总及退出码。只删除本次服务拥有的Socket路径。因为自动探针没有完整客户端驱动，`make valgrind LAB=20`明确报告不支持；不能以只运行参数帮助视为内存验收。
