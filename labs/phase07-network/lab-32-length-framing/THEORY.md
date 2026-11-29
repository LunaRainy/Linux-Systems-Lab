# 字节流上的帧状态机

本实验帧为4字节网络序长度与N字节Payload，Length只计Payload，可为0，最大65536。它不同于Taskd的Length计Opcode+Payload且最小1；两份协议不能直接混用。长度字段使用uint32_t表示，接收到后先转主机序并验证范围，再计算分配大小，不能先分配再检查。

```mermaid
stateDiagram-v2
  [*] --> Header
  Header --> Header: fewer than 4 bytes
  Header --> Body: validated length N
  Body --> Body: fewer than N bytes
  Body --> Emit: N bytes complete
  Emit --> Header: next frame, retain remaining bytes
  Header --> Error: EOF with partial header
  Body --> Error: EOF before N bytes
```

一次输入可能只包含半个Header，也可能包含多帧及下一帧前缀。解析器必须返回“消费了多少”和“是否已产出完整帧”，不能把recv调用边界作为消息边界。零长度帧在读满Header后立即完成；不能误认为TCP EOF。连接结束时若状态不在空Header，属于截断消息。

最小示例只把3转为网络序并检查4个字节，未实现增量解析。可改成256预测字节序，再用实际输出验证。协议库应由调用者拥有输入缓存；只有完整帧才向上层交付，边界检查不依赖NUL终止。

标准接口htonl/ntohl属POSIX网络接口；本任务帧格式是应用自定义，不是TCP标准。资料：[byteorder(3)](https://man7.org/linux/man-pages/man3/byteorder.3.html)、[tcp(7)](https://man7.org/linux/man-pages/man7/tcp.7.html)、[recv(2)](https://man7.org/linux/man-pages/man2/recv.2.html)。查询`man 3 htonl`、`man 7 tcp`。
