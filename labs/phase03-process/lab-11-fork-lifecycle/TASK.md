# 任务与验收协议

实现 `lab11 --children N --output PATH [--fail-fork-at K]`。N 范围 1–64；K 为可选的 1–N：第 K 次创建点模拟 `fork` 返回 -1/EAGAIN，仅影响本实验，不修改系统限制。参数或 I/O/创建失败退出 2，诊断写 stderr，stdout 不输出成功 JSON。输出文件用 O_EXCL 创建，禁止覆盖。

父变量初始为 7。第 i 个子进程（i 从 0 开始）应观察初值 7，改自己的副本为 8+i。使用明确令牌同步，按创建顺序写出一个字节 `'A'+i%26`，写入父进程在 fork 前打开的同一输出描述符；禁止以 pwrite 或各自重新 open 绕过共享偏移观察。成功时父变量仍为 7，最终文件偏移为 N。

stdout 只输出一条 JSON：`{"parent_pid":整数,"parent_value":7,"children":[{"pid":整数,"ppid":父PID,"before":7,"after":8+i}],"reaped":N,"shared_offset":N}`。children 按创建顺序排列，子 PID 互异且不同于父进程。实际输出字节由测试独立构造验证，不接受只打印伪造摘要。

接口在 include/lab.h。父进程拥有输出 FD、PID 表与结果缓存；子进程仅拥有 fork 后保留的必要 FD。要求检查 pipe/open/read/write/close/fork/waitpid；read/write 的 EINTR 和短传输要重试，EOF 不当成成功消息。部分创建失败后停止创建、通知/终止本实验子进程、回收全部已创建 PID，删除本次未完成输出文件。所有路径最多 64 个子进程，普通运行须在 5 秒内完成。

允许 POSIX fork/pipe/waitpid/read/write/lseek；禁止 system/popen、共享普通全局变量冒充 IPC、无限重试创建。完成后需用 `strace -ff -e trace=process,read,write,close,lseek` 审查真实调用及资源回收，自动测试输出不是内部设计正确性的全部证据。
