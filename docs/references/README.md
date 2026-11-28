# 参考资料与接口核验

优先查询当前机器的手册，再与标准和实现文档交叉验证。在线资料可能描述新于 Ubuntu 22.04 的接口；检查 `STANDARDS`、`HISTORY`、特性宏及版本要求。以下是资料入口，不是转载的教材内容。

| 资料 | 用途与范围 |
|---|---|
| [Linux man-pages](https://www.kernel.org/doc/man-pages/) | Linux 用户空间接口的维护项目；区分系统调用章节 2 与库函数章节 3 |
| [read(2)](https://man7.org/linux/man-pages/man2/read.2.html) / [write(2)](https://man7.org/linux/man-pages/man2/write.2.html) | 实际字节数、短读写、EINTR、错误语义 |
| [open(2)](https://man7.org/linux/man-pages/man2/open.2.html) / [fork(2)](https://man7.org/linux/man-pages/man2/fork.2.html) | open file description、进程继承及 Linux 限制 |
| [signal-safety(7)](https://man7.org/linux/man-pages/man7/signal-safety.7.html) | 异步信号安全函数和信号处理限制 |
| [epoll(7)](https://man7.org/linux/man-pages/man7/epoll.7.html) | Linux LT/ET 就绪通知，非阻塞处理要求 |
| [POSIX.1-2024 / The Open Group Base Specifications Issue 8](https://pubs.opengroup.org/onlinepubs/9799919799/) | 可移植 API 的规范，不等于所有 Linux 扩展 |
| [GNU C Library 手册](https://sourceware.org/glibc/manual/latest/html_mono/libc.html) | glibc 库行为与特性宏；另核验对应 Ubuntu glibc 版本 |
| [Linux Kernel Documentation](https://docs.kernel.org/) / [proc](https://docs.kernel.org/filesystems/proc.html) | 内核实现与 `/proc` 可见信息，版本相关 |
| [GCC Instrumentation Options](https://gcc.gnu.org/onlinedocs/gcc/Instrumentation-Options.html) | Sanitizer、覆盖率、插桩和选项兼容性 |
| [Clang AddressSanitizer](https://clang.llvm.org/docs/AddressSanitizer.html) / [ThreadSanitizer](https://clang.llvm.org/docs/ThreadSanitizer.html) | 检测能力、限制、运行时及平台要求 |
| [CMake 3.22 手册](https://cmake.org/cmake/help/v3.22/) / [Presets](https://cmake.org/cmake/help/v3.22/manual/cmake-presets.7.html) | 本仓库最低 CMake 版本对应的配置和测试接口 |
| [GDB 官方手册](https://sourceware.org/gdb/current/onlinedocs/gdb.html/) | 断点、观察点、线程、调用栈和 Core 文件 |
| [Valgrind Memcheck](https://valgrind.org/docs/manual/mc-manual.html) | 非法访问、未初始化值、泄漏种类及错误退出策略 |
| [perf 官方 Wiki](https://perfwiki.github.io/main/) | Linux 性能工具入口；硬件事件支持及权限由环境决定 |
| [Python unittest](https://docs.python.org/3.10/library/unittest.html) | Python 3.10 测试发现、断言和隔离 |

常用本地查询：

```bash
man 2 read
man 2 write
man 2 fork
man 2 mmap
man 2 epoll_wait
man 3 pthread_create
man 3 pthread_cond_wait
man 7 signal-safety
man 7 tcp
man 5 proc
```

## 补充阅读

可以使用 Michael Kerrisk 的 *The Linux Programming Interface*、Stevens/Rago 的 *Advanced Programming in the UNIX Environment*、Bryant/O'Hallaron 的 *Computer Systems: A Programmer's Perspective* 加深理解。本仓库不提供未经核验的具体页码，也不复制书籍段落。

免费作者资料入口包括 [Operating Systems: Three Easy Pieces](https://pages.cs.wisc.edu/~remzi/OSTEP/) 和 [Beej's Guide to Network Programming](https://beej.us/guide/bgnet/)。这些是补充教学资料；接口规范和 Linux 版本行为仍以标准及相应实现手册核验。

## 建设时核验记录

2026-11-29 已在线访问并核对 Linux `read(2)`、glibc、内核 proc、GCC 插桩、Clang TSan、CMake 3.22 Presets、GDB、Valgrind、perf Wiki、OSTEP 与 Beej 的官方或作者内容。Open Group 对自动抓取返回 403；保留官方标准入口，不能声称已读取被拒绝页面的条款。链接可用不代表完成所有实验的技术审校，各实验仍应列出适用接口及版本边界。

原始需求 `docs/requirements.md` 只规范化了文件末尾的单个换行，以通过 Markdown 格式检查；需求内容保持原样。
