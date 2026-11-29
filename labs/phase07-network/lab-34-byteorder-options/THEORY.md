# 编码与选项必须分开验证

主机内存中的整数布局不等于网络字节序。htonl/htons将主机整数转为大端表示，ntohl/ntohs逆变换。不要通过整型指针强转依赖对齐或主机端序；用明确字节缓冲与memcpy处理序列化。网络格式属于协议合同，不能让双方都犯同一端序错误却把回环成功当正确证明。

SO_REUSEADDR影响本地地址绑定规则，不表示可任意共享相同监听端口，也不等于SO_REUSEPORT。SO_KEEPALIVE启用连接存活探测机制，探测时序受系统配置影响，不替代应用请求期限。TCP_NODELAY控制Nagle相关行为，并不保证任意负载都更快。

Linux的SO_SNDBUF/SO_RCVBUF读回通常体现内核记账调整，可能被系统上限限制，不能假定getsockopt总等于请求值。选项设置成功与实际性能效果是不同证据，性能比较须固定连接模式、数据量、构建和运行环境。

```mermaid
flowchart LR
  A[requested option] --> B[setsockopt]
  B --> C[getsockopt observed value]
  C --> D[fixed workload repeated measurement]
  D --> E[report observations and limits]
```

最小示例把0x12345678转换后逐字节检查，完全独立于本机端序。可改为0x01000000，先预测输出，再验证。任务还要检查Socket选项与真实内核返回，示例未完成这些功能。

资料：[byteorder(3)](https://man7.org/linux/man-pages/man3/byteorder.3.html)、[socket(7)](https://man7.org/linux/man-pages/man7/socket.7.html)、[tcp(7)](https://man7.org/linux/man-pages/man7/tcp.7.html)。查询`man 3 htonl`、`man 7 socket`、`man 7 tcp`。选项属于POSIX和Linux实现的不同层次，SO_SNDBUF记账细节应标注Linux而非通用操作系统规则。
