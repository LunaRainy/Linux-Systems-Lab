# 原理、机制与生命周期

目录包含名字到inode的关联，不保证readdir返回排序结果。readdir返回借用的内部对象，需在下一次调用前复制必要字段；返回NULL同时可能表示结束或失败，应检查errno。stat跟随末端链接而lstat检查链接本身，fstat针对已打开对象。st_size是逻辑长度，st_blocks的单位在Linux接口中是512字节，稀疏文件二者可相差很大。目录的st_size和分配方式依赖文件系统，不可写死常量。遍历默认不跟随链接可避免典型链接循环，但路径被并发替换仍需错误处理；进一步安全可使用openat/fstatat。

```mermaid
flowchart LR
  U[用户态参数与缓冲] --> V[验证与获得资源]
  V --> K[系统调用 / 内核对象]
  K --> R[实际返回值与errno]
  R --> S[更新状态或清理]
  S --> U
```

标准范围：核心文件描述符与目录接口主要来自POSIX；`/proc`、st_blocks单位、O_DIRECTORY及getrusage的RSS单位等须按Linux说明核验，不是ISO C通用保证。stdio与malloc属于ISO C库，但具体系统交互取决于实现。

关键接口：lstat(2), fstat(2), opendir(3), readdir(3), closedir(3)。参数中的路径是借用字符串；成功返回的fd/流/临时文件必须明确转移或释放所有权。失败返回-1或NULL并设置errno的接口要在清理前保存错误；fread通过ferror/feof区分错误和结束，不能套用read的约定。

工程应用是具有可审计错误路径的本地数据工具。符号链接、并发修改、空间耗尽和底层存储故障限制保证范围，不能把一次本机成功推广为所有文件系统的保证。

资料：[Linux man-pages](https://man7.org/linux/man-pages/man2/stat.2.html)，[参考资料索引](../../../docs/references/README.md)。本地查询：`man lstat 2`（按函数名及章节查询，如 `man 2 read`）。
