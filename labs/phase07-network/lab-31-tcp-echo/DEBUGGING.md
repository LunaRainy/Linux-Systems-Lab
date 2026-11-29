# TCP字节与资源调查

用`strace -e trace=network,close`记录实际收发返回长度；先解释短收发，再检查偏移而非增大缓冲区掩盖问题。用回环端口0、显式就绪握手、半关闭和SO_LINGER(1,0)构造本次连接的异常，不操作无关进程。

修复后多次连接、二进制数据、3字节I/O块、空连接和RST后新连接全部通过。观察监听FD和连接FD生命周期。阶段独立故障见[本地协议故障](../debug-case/README.md)。

## 手工Valgrind联机验证

自动单进程入口不支持本实验的成功服务路径，因此元数据未声称支持make valgrind。完成核心后，在终端一运行有界服务：

```bash
timeout --kill-after=1s 10s valgrind --leak-check=full --errors-for-leak-kinds=definite --error-exitcode=99 ./build/debug/bin/lab31 serve --port 0 --max-connections 1
```

读取PORT行，终端二用本人客户端向该127.0.0.1端口发送一条TCP请求并正常结束，再检查Valgrind真实报告。超时退出不算功能通过；不得只运行--help就声称内存验证通过。也可在受控驱动中运行完整验收，仍需检查双方清理与真实错误返回。
