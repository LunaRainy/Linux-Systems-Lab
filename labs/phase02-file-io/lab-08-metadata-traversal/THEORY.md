# 原理、机制与生命周期

目录包含名字到inode的关联，不保证readdir返回排序结果。readdir返回借用的内部对象，需在下一次调用前复制必要字段；返回NULL同时可能表示结束或失败，应检查errno。stat跟随末端链接而lstat检查链接本身，fstat针对已打开对象。st_size是逻辑长度，st_blocks的单位在Linux接口中是512字节，稀疏文件二者可相差很大。目录的st_size和分配方式依赖文件系统，不可写死常量。遍历默认不跟随链接可避免典型链接循环，但路径被并发替换仍需错误处理；进一步安全可使用openat/fstatat。

```mermaid
flowchart LR
  D[opendir 获得 DIR] --> R[readdir 获得借用条目]
  R --> L[lstat: 不跟随末端链接]
  L -->|普通文件/链接| SUM[累加逻辑与分配空间]
  L -->|目录且未超限| NEXT[遍历子目录]
  NEXT --> SUM
  R -->|NULL| E[区分 EOF 与错误]
  E --> C[closedir 释放 DIR]
```

标准范围：核心文件描述符与目录接口主要来自POSIX；`/proc`、st_blocks单位、O_DIRECTORY及getrusage的RSS单位等须按Linux说明核验，不是ISO C通用保证。stdio与malloc属于ISO C库，但具体系统交互取决于实现。

关键接口：lstat(2), fstat(2), opendir(3), readdir(3), closedir(3)。参数中的路径是借用字符串；成功返回的fd/流/临时文件必须明确转移或释放所有权。失败返回-1或NULL并设置errno的接口要在清理前保存错误；fread通过ferror/feof区分错误和结束，不能套用read的约定。

工程应用是具有可审计错误路径的本地数据工具。符号链接、并发修改、空间耗尽和底层存储故障限制保证范围，不能把一次本机成功推广为所有文件系统的保证。

每次准备调用 readdir 前将 errno 清零；返回 NULL 后立即保存 errno：为零才表示正常结束。循环体中的 lstat 等操作也会改变 errno，所以不能只在整个循环开始前清零一次。d_type 可能为 DT_UNKNOWN，不能只依赖它决定类型；d_name 不能跨后续 readdir/closedir 当成自有字符串长期保存。[readdir(3)](https://man7.org/linux/man-pages/man3/readdir.3.html) 描述了这些生命周期及返回值限制。

资料：[Linux man-pages](https://man7.org/linux/man-pages/man2/stat.2.html)，[参考资料索引](../../../docs/references/README.md)。本地查询：`man 2 lstat`（按函数名及章节查询，如 `man 2 read`）。
