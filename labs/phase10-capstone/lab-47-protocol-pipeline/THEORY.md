# 原理与设计边界

TCP提供字节流，Length前缀只在应用状态机中产生消息边界。解析器至少包含READ_HEADER、VALIDATE_LENGTH、READ_BODY、EMIT和ERROR状态。喂入任意分片时保存已消费偏移，同一次输入也可能完成多帧。

```text
0..4字节头 -> 网络序长度校验 -> 1..65536字节body -> opcode/参数校验 -> 发出完整帧
     EOF:头未满则截断                    EOF:体未满则截断
```

先校验上限再分配，长度加4也要防溢出；本协议用uint32读取网络字段，但内存长度运算仍需明确size_t范围。二进制payload不能用strlen。协议格式由Taskd定义，网络字节序转换是POSIX socket接口。[byteorder(3)](https://man7.org/linux/man-pages/man3/byteorder.3.html)、[tcp(7)](https://man7.org/linux/man-pages/man7/tcp.7.html)，查询man 3 ntohl。
