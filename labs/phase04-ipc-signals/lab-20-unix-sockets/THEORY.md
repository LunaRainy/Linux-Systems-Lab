# 本地流同样需要边界

POSIX AF_UNIX 允许本机进程通信；Linux 还支持抽象名字空间，本任务只使用便于观察和清理的文件系统路径。SOCK_STREAM 保持有序字节流，但不保存 send 调用边界。应用定义长度字段，验证上限后才能分配或累积。

```text
连接: ACCEPTED -> 读4字节头 -> 校验长度 -> 累积body -> 排队发送 -> 下一帧
      EOF/协议错误/退出信号 -> 注销事件或停止线程 -> close -> 释放
监听: bind自己创建的路径 -> listen -> accept -> 停止监听 -> close -> unlink
```

recv 返回0表示对端有序关闭读取方向上的输入；shutdown 可以单独关闭一个方向。对端关闭后写入仍须处理 EPIPE/SIGPIPE，不能让一个客户杀死整个服务。将描述符整数交给工作线程之前要明确关闭权，避免复用 fd 后事件或任务操作了新连接。

路径权限、并发上限和超时是本地服务的工程约束；不应删除已存在的文件来让 bind 成功。Unix Socket 不等同于 TCP 回环，涉及网络字节序的长度编码仍由应用约定。[unix(7)](https://man7.org/linux/man-pages/man7/unix.7.html)，查询 `man 2 socketpair`、`man 2 recv`、`man 2 shutdown`。
