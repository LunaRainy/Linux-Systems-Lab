# 原理、同步与生命周期

线程池将“提交任务”和“执行任务”解耦，固定工作线程重复从有界队列取任务。队列满时必须定义策略：非阻塞提交返回EAGAIN，或等待容量；不能无界扩容。线程数量固定为1～32，任务的参数指针不会因为提交而自动深拷贝，必须明确谁负责释放。

本接口的job包含run、destroy和argument。接受成功后，线程池拥有一个任务引用：执行后或discard时恰好调用一次destroy；提交拒绝时所有权仍在调用者。destroy可为NULL表示借用参数，调用者必须让其活到close结束。工作线程不持队列锁执行任意回调，避免回调慢、递归提交或业务锁引发整个调度器阻塞。

关闭从OPEN转到DRAINING或DISCARDING，拒绝新提交并唤醒等待者。drain执行所有已接受任务；discard只跳过尚未开始的任务，不能强制终止已经运行的回调。所有运行中回调必须按合同自行结束；close等待它们并join所有worker。重复close允许成功，destroy只在close完成且没有并发调用者时消耗pool。

统计快照要在同一同步策略下读取：accepted=completed+discarded+running+queued，正常close后running=queued=0。rejected不计入accepted；completed表示run已返回并完成清理。测试用信号量阻塞一个回调，明确构造“worker忙且队列满”，验证拒绝不是靠提交速度碰运气。ASan与TSan独立构建，故意竞争样例排除在正常检测目标之外。

discarded统计的是“不再执行”的决定，决定与移出队列在同一临界区更新；对应destroy可在锁外执行，但close必须等待其完成。它不表示已强制停止一个运行中的任务，也不能替代销毁回调已执行的独立账本。

```mermaid
stateDiagram-v2
    [*] --> OPEN
    OPEN --> DRAINING: close drain
    OPEN --> DISCARDING: close discard
    DRAINING --> CLOSED: 执行完并join
    DISCARDING --> CLOSED: 丢弃排队任务/等待运行者/join
    CLOSED --> [*]: destroy
```

参考 [pthread_cond_wait(3p)](https://man7.org/linux/man-pages/man3/pthread_cond_wait.3p.html)、[pthread_join(3)](https://man7.org/linux/man-pages/man3/pthread_join.3.html)、[Clang TSan](https://clang.llvm.org/docs/ThreadSanitizer.html)。线程池是本课设计，不是POSIX标准对象。
