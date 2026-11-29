# 原理、机制与生命周期

rename在同一挂载文件系统内提供名字替换原子性，观察者不会看到半份新目标；这不等于数据已经进入稳定存储。fsync临时文件用于提交文件数据及所需元数据，rename后fsync目录用于提交名字变更；不同文件系统和存储硬件的保证仍有边界。进程SIGKILL只能模拟用户态进程在某点停止，内核页缓存仍在，不能替代真实断电验证。临时文件应在目标目录中以不可预测唯一名字和安全权限创建；清理只能处理明确属于本工具的普通文件，避免删除他人内容。

```mermaid
flowchart LR
  CREATE[同目录 mkstemp: 0600] --> W[完整写入临时文件]
  W --> FS[fsync 临时文件]
  FS --> RN[rename 替换名字]
  RN --> DS[fsync 父目录]
  DS --> SUCCESS[报告成功]
  W -->|失败| CL[删除拥有的临时文件]
  FS -->|失败| CL
  RN -->|之后失败| LIMIT[报告可能已替换: 不能声称回滚]
```

标准范围：核心文件描述符与目录接口主要来自POSIX；`/proc`、st_blocks单位、O_DIRECTORY及getrusage的RSS单位等须按Linux说明核验，不是ISO C通用保证。stdio与malloc属于ISO C库，但具体系统交互取决于实现。

关键接口：mkstemp(3), fsync(2), rename(2), open(2), unlink(2)。参数中的路径是借用字符串；成功返回的fd/流/临时文件必须明确转移或释放所有权。失败返回-1或NULL并设置errno的接口要在清理前保存错误；fread通过ferror/feof区分错误和结束，不能套用read的约定。

工程应用是具有可审计错误路径的本地数据工具。符号链接、并发修改、空间耗尽和底层存储故障限制保证范围，不能把一次本机成功推广为所有文件系统的保证。

资料：[Linux man-pages](https://man7.org/linux/man-pages/man2/fsync.2.html)，[参考资料索引](../../../docs/references/README.md)。本地查询：`man 3 mkstemp`（按函数名及章节查询，如 `man 2 read`）。
