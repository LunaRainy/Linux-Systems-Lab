# 信号是异步通知

POSIX sigaction 安装处理动作，信号掩码决定信号当前能否递送；进程的待决状态与掩码是不同概念。普通信号通常不累计实例，不能当作可靠任务队列。SIGKILL 和 SIGSTOP 不能被捕获、忽略或屏蔽。

```text
设置掩码/处理动作 -> 发布 READY -> 检查标志
                                  | 无事件
                                  v
                  原子换掩码并等待 -> 处理函数最小通知
                                  -> 主流程处理/回收/退出
```

处理函数可以打断 libc 内部状态更新，因此许多库调用不是异步信号安全的。volatile sig_atomic_t 可用于规定范围内的单线程处理函数标志，不是通用线程同步方案。SA_RESTART 不保证所有阻塞接口都自动重启，调用者仍检查 EINTR 及退出条件。

SIGCHLD 只是提示状态可能改变，一次通知后循环 waitpid(..., WNOHANG) 收集所有已退出子进程。工程上将日志、销毁和 join/wait 放在主流程执行。[sigaction(2)](https://man7.org/linux/man-pages/man2/sigaction.2.html)、[signal-safety(7)](https://man7.org/linux/man-pages/man7/signal-safety.7.html)，查询 `man 2 sigprocmask`、`man 2 sigsuspend`。
