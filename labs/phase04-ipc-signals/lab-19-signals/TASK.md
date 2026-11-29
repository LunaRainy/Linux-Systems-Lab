# 实验任务

实现 `lab19`：先安装处理策略及屏蔽策略，输出并刷新 `READY\n` 后等待信号。收到 SIGTERM 或 SIGINT 后在主执行流清理，分别输出 `STOP SIGTERM\n` 或 `STOP SIGINT\n` 并返回0。收到一次 SIGUSR1 时主执行流输出 `USR1 1\n`，继续服务；后续逐个确认的 SIGUSR1 计数递增。标准信号可能合并，不承诺紧密连发的计数。

`lab19 --spawn-child` 在 READY 后创建一个退出码23的子进程；SIGCHLD 通知主流程，用 waitpid 回收并输出 `CHILD 23\n`，继续等待退出信号。`lab19 --pipe-check` 在本进程受控创建无读端管道，忽略/阻塞 SIGPIPE，确认 write 返回 EPIPE 后输出 `EPIPE\n` 并返回0。其他参数非零退出、stderr非空。

异步处理函数只设置 volatile sig_atomic_t 标志，或使用明确信号安全的 self-pipe 写入；禁止 printf、malloc、普通 Mutex 和复杂日志。用信号屏蔽+sigsuspend/self-pipe 消除“检查状态后才休眠”的丢唤醒窗口，不能用 sleep 轮询。最多1个子进程；正常退出回收并关闭全部资源。测试只向自己启动的程序发信号，单次等待≤3秒。

验收涵盖 TERM/INT、非终止通知、SIGCHLD 回收、SIGPIPE/EPIPE 和非法参数。完成需解释 READY 的同步意义并提交知识检查及个人报告。
