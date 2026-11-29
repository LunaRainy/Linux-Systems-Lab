# 从应用观察到TCP状态

连接拒绝、连接超时、正常FIN和RST是不同现象。ECONNREFUSED通常表示目标未监听或收到明确拒绝；超时表示期限内没有完成，不能据此断言服务器不存在。半关闭仅结束一个方向，另一方向仍可传输。RST可能使正在进行或后续操作报告ECONNRESET/EPIPE，具体调用时机要用实际证据解释。

```mermaid
sequenceDiagram
  participant C as Client
  participant S as Local controlled peer
  C->>S: connect / handshake
  C->>S: data then shutdown write
  S-->>C: observe EOF, still send response
  S-->>C: close write direction
```

背压从应用慢读经接收缓冲和TCP窗口影响发送方；非阻塞send遇EAGAIN不表示连接损坏，也不表示之前发送的数据丢失。本实验用小的Socket缓冲、明确握手和不读取的受控对端复现，而非大量数据耗尽宿主内存。

最小示例用AF_UNIX socketpair隔离演示shutdown写方向后对端读到EOF但仍可反向写。它展示Socket方向性，不用于推断TCP握手或抓包字段。把SHUT_WR改SHUT_RDWR前先预测反向行为；保持测试有界。

ss和/proc是Linux观察工具；tcpdump/Wireshark抓包需要相应权限，默认课程不要求root。抓包权限不足应记录限制并继续应用层验证，不能自动sudo、更改全局capability或抓取无关流量。资料：[tcp(7)](https://man7.org/linux/man-pages/man7/tcp.7.html)、[shutdown(2)](https://man7.org/linux/man-pages/man2/shutdown.2.html)、[socket(7)](https://man7.org/linux/man-pages/man7/socket.7.html)、[Wireshark User Guide](https://www.wireshark.org/docs/wsug_html_chunked/)。查询`man 7 tcp`、`man 2 shutdown`、`man ss`、`man tcpdump`。
