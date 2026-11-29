# 有界本地诊断探针

实现`lab35 probe MODE`，MODE为refused/half-close/reset/backpressure。只在127.0.0.1使用内核分配端口，最多父子2进程、8个FD、1MiB用户缓冲、3秒。fork成功后每条路径均回收。stdout输出一条JSON，含mode、port（1–65535）、elapsed_ms（0–3000），以及下列真实观测，不固定PID/端口/时长：

- refused：持有已bind但未listen的Socket，对该端口connect，输出connect_errno='ECONNREFUSED'。保持端口所有权避免竞争，不能连接随机未占用端口赌结果。
- half-close：真实TCP客户端发送4字节ping后SHUT_WR，对端读到EOF但仍发送after-fin；输出sent=4、received='after-fin'、server_saw_eof=true。
- reset：双方握手后，对端设置SO_LINGER为on/0并close，本端recv观察ECONNRESET，输出recv_errno='ECONNRESET'。使用管道确认事件顺序，不靠sleep。
- backpressure：对端SO_RCVBUF设4096且暂不read，客户端SO_SNDBUF设4096、非阻塞send，最多发送1MiB；观察EAGAIN后通知对端退出。输出saw_eagain=true、bytes_accepted为实际正整数且≤1048576、buffer_limit=1048576。

正常观测成功退出0；参数/设置/观测不符退出2、诊断stderr。若运行环境确实不能复现，明确失败和环境数据，不打印期待结果。不以延长sleep代替同步。禁止修改网络配置、访问外部服务或无界发送。

可选`--wait-stdin`：准备好本次端口后先flush `PORT N`，等待stdin一个字节（最多3秒）再进行探针，最后输出JSON。这用于本人在另一个终端对确切本地端口运行ss或已有权限的tcpdump；默认自动测试不抓包。抓包前用户应确认现有权限，过滤`host 127.0.0.1 and tcp port N`，限制时间/包数/文件规模，完成后停止自己的捕获进程。

人工报告分析握手、FIN、RST与背压证据，区分应用日志与抓包结论。无抓包权限时如实记录未运行，不声称已观察TCP报文。接口见include/lab.h，probe结果属于调用者，父进程拥有全部子进程和同步FD。
