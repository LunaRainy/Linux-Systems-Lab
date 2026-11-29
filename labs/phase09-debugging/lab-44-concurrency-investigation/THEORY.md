# 原理与诊断边界

并发错误需要描述参与线程、共享对象、同步关系及触发条件。单个线程栈只能解释暂停位置，所有线程栈和持锁/等待图才能支持循环等待假设；TSan报告冲突访问及线程创建位置，仍需回到资源所有权和业务不变量解释原因。

条件变量通知不保证谓词成立，线程参数的指针也不因为pthread_create而被复制成独立对象。即使任务输出偶然正确，提前free或未同步访问仍可能存在。测试用barrier/信号量控制“对象已释放后才访问”或“两个线程已各持一把锁”的条件，避免把随机高负载当唯一复现方法。

修复同时验证进展与结果。消除死锁却跳过任务、关闭TSan、取消可能持锁的线程、把所有工作移回main，都没有满足原并发行为。线程回收前不能销毁其仍使用的互斥量、条件变量、任务数组或信号量。

```mermaid
flowchart LR
  C[显式构造触发条件] --> O[线程栈/TSan/资源观察]
  O --> H[同步或生命周期假设]
  H --> R[学习者修复]
  R --> I[进展+唯一任务ID+回收验证]
```

参考[GDB线程调试](https://sourceware.org/gdb/current/onlinedocs/gdb.html/Threads.html)、[Clang TSan](https://clang.llvm.org/docs/ThreadSanitizer.html)、[pthread_cond_wait(3p)](https://man7.org/linux/man-pages/man3/pthread_cond_wait.3p.html)。查询`man 3 pthread_join`。
