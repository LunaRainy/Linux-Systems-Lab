# 原理与设计边界

任务的排队、运行、完成、超时和拒绝是不同状态。拒绝发生在接受之前；完成和超时是互斥终态。worker可能在主线程判定超时后返回，必须用一个统一状态转换裁决结果是否还能发布。

```text
SUBMITTED -> QUEUED -> RUNNING -> COMPLETED
      |         |         -> TIMED_OUT (迟到结果丢弃)
      -> REJECTED
关闭: 禁止新提交 -> drain/取消策略 -> 唤醒等待者 -> join -> 销毁队列/锁
```

条件变量使用循环检查谓词。队列满的确定性测试使用门闩而非调度运气；部分pthread_create失败也要通知已启动worker退出并join。pthread接口通常直接返回错误编号，不用errno替代检查。[pthread_create(3)](https://man7.org/linux/man-pages/man3/pthread_create.3.html)、[pthread_cond_wait(3)](https://man7.org/linux/man-pages/man3/pthread_cond_wait.3.html)。
