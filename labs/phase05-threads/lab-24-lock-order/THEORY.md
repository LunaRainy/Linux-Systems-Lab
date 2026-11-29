# 原理、同步与生命周期

死锁是线程之间形成循环等待，例如A持锁0等待锁1，同时B持锁1等待锁0。系统可能继续调度其他线程，但这些线程无法前进。统一对同一组锁使用全局顺序可以破坏循环等待条件；把sleep加在两次加锁之间只改变时序，不消除缺陷。

活锁与死锁不同：线程可能不断运行、释放、重试，却不完成有意义的任务。无界trylock重试会增加CPU使用并造成饥饿，不能把“没有阻塞”当作进展。调试时同时观察线程栈、锁所有权、完成计数和CPU时间。

本实验两账户转账需要同时保护余额及总额不变量。每次按账户索引升序加锁、逆序释放，操作方向不能决定锁顺序；从较高索引转到较低索引仍按相同全局规则。自转账要在获取同一把非递归锁两次之前明确处理，不能假设pthread_mutex_lock自动识别并修复。

故障程序用barrier让两个线程各持一把锁后再取另一把，确定形成循环等待，外部超时只终止本实验进程组。学习者在GDB中用info threads和thread apply all bt收集证据，再修改学生核心。正常验收不得依靠sleep、随机调度或线程强制取消。destroy发生在所有工作线程join之后。

```mermaid
flowchart LR
    A[Thread A 持有 Lock 0] --> L1[等待 Lock 1]
    L1 --> B[Thread B 持有 Lock 1]
    B --> L0[等待 Lock 0]
    L0 --> A
```

参考 [pthread_mutex_lock(3p)](https://man7.org/linux/man-pages/man3/pthread_mutex_lock.3p.html)、[GDB Threads](https://sourceware.org/gdb/current/onlinedocs/gdb.html/Threads.html)。查询 `man 3 pthread_barrier_wait`。
