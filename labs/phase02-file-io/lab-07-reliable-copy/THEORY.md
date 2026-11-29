# 原理、机制与生命周期

复制的难点不是循环本身，而是目标打开方式及失败原子性。O_EXCL|O_CREAT将不存在检查与创建结合，避免单独exists检查的竞态。允许覆盖时仍必须在截断前确认源/目标不是同一inode；路径字符串不同不代表资源不同。fstat检查已打开对象，减少路径替换带来的TOCTOU窗口。数据路径应使用有界缓冲区，空间复杂度O(buffer)而不是O(file)。复制失败时已经写出的新目标如何清理必须明示，不能假装已经完成；本实验要求清理本次新建的未完成目标，覆盖旧目标的失败不承诺回滚。

```mermaid
flowchart LR
  S[打开源并 fstat] --> T[打开目标: 默认 O_CREAT/O_EXCL]
  T --> I[已打开 fd 的 dev/ino 身份检查]
  I -->|同对象| REJECT[拒绝并保留源内容]
  I -->|不同且授权覆盖| TRUNC[ftruncate]
  I -->|新建| COPY[有界缓冲循环]
  TRUNC --> COPY
  COPY -->|失败| CLEAN[关闭 fd; 清理本次新建的部分目标]
  COPY -->|完成| DONE[检查关闭结果后成功]
```

标准范围：核心文件描述符与目录接口主要来自POSIX；`/proc`、st_blocks单位、O_DIRECTORY及getrusage的RSS单位等须按Linux说明核验，不是ISO C通用保证。stdio与malloc属于ISO C库，但具体系统交互取决于实现。

关键接口：open(2), fstat(2), read(2), write(2), close(2)。参数中的路径是借用字符串；成功返回的fd/流/临时文件必须明确转移或释放所有权。失败返回-1或NULL并设置errno的接口要在清理前保存错误；fread通过ferror/feof区分错误和结束，不能套用read的约定。

工程应用是具有可审计错误路径的本地数据工具。符号链接、并发修改、空间耗尽和底层存储故障限制保证范围，不能把一次本机成功推广为所有文件系统的保证。

资料：[Linux man-pages](https://man7.org/linux/man-pages/man2/open.2.html)，[参考资料索引](../../../docs/references/README.md)。本地查询：`man 2 open`（按函数名及章节查询，如 `man 2 read`）。
