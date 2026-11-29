# TCP是有序字节流

TCP负责连接中的可靠有序字节传输，但不会保留应用一次send的消息边界。recv返回当前可取得的字节数，可能少于请求长度；0代表对端写方向已经结束，-1需检查errno。send成功仅表示本地栈接受这些字节，不等于对端应用已处理。短写、EINTR和对端中断都不能当作完整成功。

```mermaid
sequenceDiagram
  participant C as Client
  participant S as Server
  S->>S: socket / bind(loopback,0) / listen
  C->>S: connect
  S->>S: accept -> connection fd
  C->>S: byte fragments
  S-->>C: echoed byte fragments
  C->>S: shutdown(SHUT_WR)
  S-->>C: remaining bytes then FIN
```

监听FD和连接FD有独立生命周期，关闭一个连接不等于关闭监听服务。bind端口0后getsockname取得实际端口，避免测试“找空闲端口再释放”的竞争窗口。默认127.0.0.1限制本机访问；它不是身份认证，不能把回环服务当作可直接部署的安全边界。

阻塞服务中，慢读者可能使send阻塞；本任务有界连接/字节/时间，后续事件循环阶段再解决多连接背压。使用MSG_NOSIGNAL属于Linux可用方案；POSIX实现也可通过明确SIGPIPE策略处理EPIPE，不要让单个断连意外杀死服务。

最小示例只socket/bind/getsockname后关闭，证明端口由内核分配且地址是回环，并未实现Echo。可把端口改为本次持有的端口再尝试第二次bind，观察EADDRINUSE；不要绑定公网地址或修改系统网络参数。

资料：[socket(2)](https://man7.org/linux/man-pages/man2/socket.2.html)、[tcp(7)](https://man7.org/linux/man-pages/man7/tcp.7.html)、[recv(2)](https://man7.org/linux/man-pages/man2/recv.2.html)、[send(2)](https://man7.org/linux/man-pages/man2/send.2.html)、[shutdown(2)](https://man7.org/linux/man-pages/man2/shutdown.2.html)。查询`man 7 tcp`、`man 2 recv`、`man 2 send`。Socket接口是POSIX，Linux-specific标志须单独说明。
