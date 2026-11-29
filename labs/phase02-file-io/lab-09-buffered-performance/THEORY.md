# 原理、机制与生命周期

stdio缓冲可合并多个小应用读取到较少内核读取，fread调用数不等于系统调用数。pread在给定偏移读取，不改变open file description偏移，适合独立分块读取；它并不绕过页缓存。墙钟时间包含调度与I/O等待，进程CPU时间只统计进程执行；二者不能互换。Linux getrusage.ru_maxrss是进程至今的峰值KiB，而不是本次操作的净分配。第一次读取和后续读取可能冷热缓存不同，固定环境、重复至少5次并报告中位数和波动才有比较价值。

```mermaid
flowchart LR
  APP[应用 fread 调用] --> BUF[libc 用户态缓冲]
  BUF -->|缓冲不足时 read| CACHE[内核页缓存]
  SYS[应用 read/pread] --> CACHE
  CACHE -->|缺页/未命中| DISK[存储 I/O]
  CLOCK[墙钟: 执行+等待] --> RECORD[真实测量记录]
  CPU[进程 CPU: 执行时间] --> RECORD
```

标准范围：核心文件描述符与目录接口主要来自POSIX；`/proc`、st_blocks单位、O_DIRECTORY及getrusage的RSS单位等须按Linux说明核验，不是ISO C通用保证。stdio与malloc属于ISO C库，但具体系统交互取决于实现。

关键接口：fread(3), pread(2), clock_gettime(2), getrusage(2)。参数中的路径是借用字符串；成功返回的fd/流/临时文件必须明确转移或释放所有权。失败返回-1或NULL并设置errno的接口要在清理前保存错误；fread通过ferror/feof区分错误和结束，不能套用read的约定。

工程应用是具有可审计错误路径的本地数据工具。符号链接、并发修改、空间耗尽和底层存储故障限制保证范围，不能把一次本机成功推广为所有文件系统的保证。

资料：[Linux man-pages](https://man7.org/linux/man-pages/man2/pread.2.html)，[参考资料索引](../../../docs/references/README.md)。本地查询：`man 3 fread`（按函数名及章节查询，如 `man 2 read`）。
