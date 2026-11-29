# 阻塞TCP服务与客户端

实现两种模式：

- `lab31 serve --port P --max-connections N [--io-chunk B]`：P为0–65535，N为1–32，B为1–4096（默认4096）。只bind127.0.0.1，成功listen后stdout输出并flush `PORT 实际端口`。依次服务N个连接，每连接最多1MiB数据，收到多少就原样回送多少；recv到EOF后完成余下发送并close。N个处理完正常退出0。
- `lab31 connect --port P [--io-chunk B]`：P为1–65535，读stdin原始字节、发送并验证收到的Echo，stdout只输出实际Echo字节；发送方向完成后shutdown(SHUT_WR)，收完再close。输入不超过1MiB。必须避免仅发送所有数据而不读取造成双方阻塞，可按有界块发送并收齐该块后继续。

--io-chunk同时限制每次recv/send调用的最大字节数，供测试确定性制造多次I/O；不能把一次调用当作完整请求。二进制0、空输入及跨多个缓冲区必须正确。参数/系统调用/连接错误退出2并诊断stderr；正常stdout不得夹带日志。服务仅一次连接错误时回收该连接并继续剩余预算，严重监听错误退出2。所有资源归当前进程所有。

检查socket/bind/listen/accept/connect/recv/send/shutdown/close返回；处理EINTR、短收发、EPIPE/ECONNRESET。禁止system/popen或以stdio文本函数处理二进制数据。不得默认公网监听，普通测试不访问外部网络。测试服务由PORT握手确认就绪，不以sleep等待启动。外部压力测试不在本实验范围。
