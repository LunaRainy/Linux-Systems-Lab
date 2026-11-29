# 原理、同步与生命周期

线程共享进程地址空间、文件描述符及多数进程资源，每个线程拥有自己的调用栈和线程标识。共享意味着另一线程可以读写某个堆对象，不意味着未同步访问自动安全。pthread_t 是不透明标识，比较应使用 pthread_equal，不能假定与 Linux TID 或进程 PID 相同。

pthread_create 的 start_routine 接收一个 void* 参数，只复制指针值，不复制所指对象。创建返回后，父线程与新线程谁先执行没有固定保证；把循环变量地址反复传给多个线程会使它们读取同一位置。传入数组元素或堆任务对象时必须确保生命周期覆盖所有使用。pthread 函数多数直接返回错误编号，不是返回 -1 后读取 errno。

joinable 线程执行结束仍需 pthread_join 回收相关线程资源；join 同时让调用者获得线程返回值。返回指向退出线程局部栈的地址无效。detached 线程终止时自动回收线程资源，不能再 join；detach 不意味着主线程退出后它还能继续执行。若主线程要等待 detached 任务完成，必须另建同步协议，并把“完成通知”和“已不再访问共享对象”的时序定义清楚。

本实验 join 模式以成功 join 建立结果可见性；detach 模式使用 POSIX 信号量/受保护完成计数等待，不用 sleep 或 volatile。所有线程结束后才销毁公共对象。线程创建发生部分失败时，应通知已创建线程退出并回收其资源，不能遗失已有句柄。pthread 由用户态库与 Linux 内核任务机制协作实现，具体栈映射与调度不是 ISO C 保证。

```mermaid
stateDiagram-v2
    [*] --> Created: pthread_create 成功
    Created --> Running
    Running --> Terminated
    Terminated --> Reclaimed: joinable + pthread_join
    Running --> Detached: pthread_detach
    Detached --> Reclaimed: 线程结束
    Reclaimed --> [*]
```

参考 [pthread_create(3)](https://man7.org/linux/man-pages/man3/pthread_create.3.html)、[pthread_join(3)](https://man7.org/linux/man-pages/man3/pthread_join.3.html)、[pthread_detach(3)](https://man7.org/linux/man-pages/man3/pthread_detach.3.html)。查询 `man 7 pthreads`。
