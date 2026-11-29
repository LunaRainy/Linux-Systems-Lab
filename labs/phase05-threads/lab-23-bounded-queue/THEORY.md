# 原理、同步与生命周期

条件变量本身不保存“已经发生一次通知”的消息。共享谓词（队列非空、队列未满、已关闭）在互斥锁保护下决定线程是否可以继续。pthread_cond_wait原子地释放关联互斥锁并进入等待，返回前重新持有它；返回不保证谓词仍然为真，可能虚假唤醒，也可能被另一消费者抢先处理，所以必须while检查。

有界环形队列保存head、tail、size、capacity及closed。所有索引与size的转变在同一互斥区内完成。多个生产者/消费者不能靠volatile或分别保护head和tail却漏掉size不变量。满队列的push等待not_full，空队列的pop等待not_empty；状态改变后通知可能受益的等待者。

close不是destroy。关闭后新push失败，已有元素继续被pop，空且关闭的pop返回结束；close要broadcast两类条件，避免生产者或消费者永远等待。销毁前由调用者join所有使用队列的线程。队列复制uint64_t任务编号，不拥有调用者的其他指针，避免隐藏的跨线程对象生命周期。

实验用独立编号账本检查遗漏/重复，不能只用数量或总和，因为重复与遗漏可能抵消。故障复现和测试通过屏障/信号量协调，不依赖延长sleep。错误清理仍需保持锁与条件变量生命周期一致，不能取消一个可能持锁的任意线程来“修复”死锁。

```mermaid
stateDiagram-v2
    [*] --> OpenEmpty
    OpenEmpty --> OpenNonempty: push + not_empty
    OpenNonempty --> OpenEmpty: 最后一次pop
    OpenNonempty --> OpenFull: push到上限
    OpenFull --> OpenNonempty: pop + not_full
    OpenEmpty --> ClosedEmpty: close + broadcast
    OpenNonempty --> ClosedNonempty: close + broadcast
    OpenFull --> ClosedNonempty: close + broadcast
    ClosedNonempty --> ClosedEmpty: 排空
    ClosedEmpty --> [*]: 无使用者后destroy
```

参考 [pthread_cond_wait(3p)](https://man7.org/linux/man-pages/man3/pthread_cond_wait.3p.html)、[pthread_cond_broadcast(3p)](https://man7.org/linux/man-pages/man3/pthread_cond_broadcast.3p.html)。查询 `man 3 pthread_cond_wait`。
