# 地址空间复制与内核对象共享

`fork()` 是 POSIX 接口：成功后父进程取得子 PID、子进程取得 0，失败返回 -1 且没有新子进程。两条执行流从同一调用之后继续，先后次序没有保证。Linux 常使用写时复制降低初始地址空间复制成本；这不表示父子能用普通变量通信，也不能用物理页地址推断验证。

```mermaid
sequenceDiagram
  participant P as Parent
  participant K as Kernel
  participant C as Child
  P->>K: fork()
  K-->>P: child PID
  K-->>C: 0
  P->>C: pipe token
  C->>P: result then _exit
  P->>K: waitpid(child)
```

父子文件描述符表分开，但对应项引用同一 open file description，因此共享文件偏移。关闭一个副本只减少对应引用；所有写端关闭后，读管道才能观察 EOF。这里的进程同步由管道令牌建立，不由调度顺序或延长 sleep 建立。

每次 fork 后必须分开列出本进程拥有的管道两端；父进程保存并最终回收每个成功创建的 PID。子进程在 exec 前失败用 `_exit`，防止再次刷新继承的 stdio 缓冲。多线程进程 fork 后 exec 前还受异步信号安全限制，本实验限定单线程。

最小示例：先建立管道，子进程只读一个令牌，父进程写令牌后等待；`write` 输出一个固定短句。它不实现多子进程的结果收集、文件偏移观察或 COW 任务。可把父进程写端的 close 暂时移到等待之后，观察是否影响 EOF；修改前写下预测，使用超时保护，不以挂起当作正常完成。

工程用途包括命令执行器及进程隔离。进程数必须受界限控制，部分创建失败时仍要关闭本次资源并回收已创建子进程。实际 COW 性能与内核、页大小、内存压力有关。

资料：[fork(2)](https://man7.org/linux/man-pages/man2/fork.2.html)、[pipe(2)](https://man7.org/linux/man-pages/man2/pipe.2.html)、[wait(2)](https://man7.org/linux/man-pages/man2/waitpid.2.html)。查询：`man 2 fork`、`man 2 pipe`、`man 2 waitpid`。
