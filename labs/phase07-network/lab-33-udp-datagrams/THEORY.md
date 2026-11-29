# UDP边界与应用重试

UDP保留数据报边界，但不保证到达、顺序或去重。一次接收缓冲不足会截断该数据报；剩余字节不会在下一次recv中继续出现。0字节UDP数据报是有效传输事件，不能照搬TCP的EOF解释。对于本任务应用格式，0字节数据报因缺少ID而无效，这是应用限制而非UDP限制。

```mermaid
sequenceDiagram
  participant C as Client
  participant P as Local fault proxy
  C->>P: ID7 + payload
  P--xC: drop first response
  C->>P: retry same ID7
  P-->>C: stale ID6 (ignore)
  P-->>C: ID7 response
  P-->>C: duplicate ID7 (do not deliver twice)
```

超时只表示在期限前没有收到匹配响应，不证明请求没有被服务执行。具有副作用的操作重试需要幂等性或服务端去重；Echo演示不能推广成恰好一次语义。请求ID必须按网络序编码，客户端只接受当前ID与期望对端，过期/未来ID不被当作当前结果。

最小示例在一个回环UDP Socket向自身发送单个数据报并接收，说明边界而未实现客户端重试。把Payload改成0字节并观察recv长度0；不要当作连接关闭。接收截断使用recvmsg的MSG_TRUNC判断；Linux recv标志细节与POSIX可移植接口行为需查对应man说明。

资料：[udp(7)](https://man7.org/linux/man-pages/man7/udp.7.html)、[recv(2)](https://man7.org/linux/man-pages/man2/recv.2.html)、[sendto(2)](https://man7.org/linux/man-pages/man2/send.2.html)。查询`man 7 udp`、`man 2 recvmsg`。异常由本地测试代理可控注入，不用公网丢包或系统tc配置。
