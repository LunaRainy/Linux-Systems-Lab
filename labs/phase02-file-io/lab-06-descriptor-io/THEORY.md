# 原理、机制与生命周期

文件描述符是进程fd表的索引；open创建 open file description，保存偏移及状态标志。lseek改变该描述的偏移，并不读取数据。read返回正数表示实际字节数，返回0才表示EOF，-1需要检查errno；短读本身不表示EOF。write成功也可能只提交部分字节；应处理剩余部分。用户缓冲区与内核页缓存不同，不能把write返回成功解释为持久化。fd由成功open者负责close，借用的stdout不由转换函数关闭。非阻塞fd遇EAGAIN应等待就绪或按合同返回，不能忙等。

```mermaid
flowchart LR
  U[用户态参数与缓冲] --> V[验证与获得资源]
  V --> K[系统调用 / 内核对象]
  K --> R[实际返回值与errno]
  R --> S[更新状态或清理]
  S --> U
```

标准范围：核心文件描述符与目录接口主要来自POSIX；`/proc`、st_blocks单位、O_DIRECTORY及getrusage的RSS单位等须按Linux说明核验，不是ISO C通用保证。stdio与malloc属于ISO C库，但具体系统交互取决于实现。

关键接口：open(2), read(2), write(2), close(2), lseek(2)。参数中的路径是借用字符串；成功返回的fd/流/临时文件必须明确转移或释放所有权。失败返回-1或NULL并设置errno的接口要在清理前保存错误；fread通过ferror/feof区分错误和结束，不能套用read的约定。

工程应用是具有可审计错误路径的本地数据工具。符号链接、并发修改、空间耗尽和底层存储故障限制保证范围，不能把一次本机成功推广为所有文件系统的保证。

资料：[Linux man-pages](https://man7.org/linux/man-pages/man2/read.2.html)，[参考资料索引](../../../docs/references/README.md)。本地查询：`man open 2`（按函数名及章节查询，如 `man 2 read`）。
