# 原理、机制与生命周期

文件描述符是进程fd表的索引；open创建 open file description，保存偏移及状态标志。lseek改变该描述的偏移，并不读取数据。read返回正数表示实际字节数，返回0才表示EOF，-1需要检查errno；短读本身不表示EOF。write成功也可能只提交部分字节；应处理剩余部分。用户缓冲区与内核页缓存不同，不能把write返回成功解释为持久化。fd由成功open者负责close，借用的stdout不由转换函数关闭。非阻塞fd遇EAGAIN应等待就绪或按合同返回，不能忙等。

```mermaid
flowchart LR
  FD[进程 fd 表中的整数索引] --> OFD[open file description: 偏移/状态]
  OFD --> FILE[内核文件对象与页缓存]
  READ[read: 返回实际 n 字节] --> OFD
  READ --> USER[用户缓冲区]
  SEEK[lseek: 只改变偏移] --> OFD
  USER --> WRITE[write: 可能只提交部分]
```

标准范围：核心文件描述符与目录接口主要来自POSIX；`/proc`、st_blocks单位、O_DIRECTORY及getrusage的RSS单位等须按Linux说明核验，不是ISO C通用保证。stdio与malloc属于ISO C库，但具体系统交互取决于实现。

关键接口：open(2), read(2), write(2), close(2), lseek(2)。参数中的路径是借用字符串；成功返回的fd/流/临时文件必须明确转移或释放所有权。失败返回-1或NULL并设置errno的接口要在清理前保存错误；fread通过ferror/feof区分错误和结束，不能套用read的约定。

工程应用是具有可审计错误路径的本地数据工具。符号链接、并发修改、空间耗尽和底层存储故障限制保证范围，不能把一次本机成功推广为所有文件系统的保证。

read/write 返回 -1/EINTR 时可按合同重试；Linux 上 close 的错误处理不能照搬该循环。Linux 通常在报告后续错误前已释放 fd 号码，再次 close 可能误关被复用的号码。因此检查并记录 close 的失败，不盲目重试；这是 Linux 语义，不能当作所有 POSIX 实现的通用规则。另见 [close(2) 的 Caveats](https://man7.org/linux/man-pages/man2/close.2.html)。

资料：[Linux man-pages](https://man7.org/linux/man-pages/man2/read.2.html)，[参考资料索引](../../../docs/references/README.md)。本地查询：`man 2 open`（按函数名及章节查询，如 `man 2 read`）。
