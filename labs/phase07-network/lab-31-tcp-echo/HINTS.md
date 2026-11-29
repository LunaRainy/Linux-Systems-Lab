# 三级提示

<details><summary>Level1：把连接和字节计数分开</summary>
画出监听FD与连接FD的所有权；对每次recv得到的n字节，说明send偏移应如何推进。</details>
<details><summary>Level2：为半关闭保留独立状态</summary>
服务启动后公布实际端口；连接循环每次保留未发送部分。客户端发送方向结束不表示读方向结束，收完回声后才释放连接。</details>
<details><summary>Level3：局部API</summary>
bind使用`htons(port)`，getsockname返回长度参数是值结果参数。`send(fd, data+offset, length-offset, flags)`返回正值时只推进该返回值，EINTR保持偏移。</details>
