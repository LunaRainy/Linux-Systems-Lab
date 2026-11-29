# 原理、同步与生命周期

两个线程对同一普通对象存在未按同步关系排序的冲突访问，且至少一个是写，就可能构成C内存模型的数据竞争；这种程序具有未定义行为。counter++不是不可分割事务，不能把“CPU的加法很快”当成互斥保证。volatile不建立线程间同步，也不能让读改写变为原子操作。

pthread_mutex保护临界区，多步不变量可在同一把锁下整体维护。所有访问共享普通计数器的位置都要遵守同一锁协议，不能只锁写不锁读。成功加锁/解锁建立必要的同步关系；销毁互斥锁前必须保证没有线程正在使用或等待它。

C11原子操作也可在C17程序中使用。atomic_fetch_add执行原子的读改写；仅用于互相独立的计数时，memory_order_relaxed可以保证计数更新不丢失，却不发布其他非原子数据。本实验结果在join所有工作线程后读取；不能把该计数器当成任意对象已初始化的信号。原子类型是否lock-free取决于目标与实现，不能推广为所有平台无锁。

TSan通过动态执行观察竞争；报告是调查证据，无报告也不能证明所有路径安全。故意不安全版本仅放debug-case，不加入默认基础设施测试及正常TSan集合。优化器可改变未定义行为的表现，不能要求不安全版本每次都显示小于期望的结果。

```mermaid
sequenceDiagram
    participant A as Thread A
    participant B as Thread B
    participant M as Shared counter
    A->>M: 普通读取得到旧值
    B->>M: 普通读取得到同一旧值
    A->>M: 写入+1
    B->>M: 写入+1（可能覆盖）
    Note over A,M: 正确版本用mutex临界区或atomic RMW
```

参考 [pthread_mutex_lock(3p)](https://man7.org/linux/man-pages/man3/pthread_mutex_lock.3p.html)、[GCC atomic memory model](https://gcc.gnu.org/onlinedocs/gcc/_005f_005fatomic-Builtins.html)（GNU内建与ISO C stdatomic.h须区分）、[Clang TSan](https://clang.llvm.org/docs/ThreadSanitizer.html)。查询 `man 7 pthreads`。
