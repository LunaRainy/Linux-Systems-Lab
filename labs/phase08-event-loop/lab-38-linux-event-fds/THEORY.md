# 原理与工程边界

Linux的eventfd以64位计数器聚合通知，多个写入不一定对应同样次数的read事件；应用任务队列仍需自己的同步和所有权。timerfd返回已发生的到期次数，忙碌时可能大于1。signalfd读取已屏蔽信号记录，不能同时让异步处理策略争用同一信号。

```text
主线程先屏蔽INT/TERM -> 创建工作线程(继承掩码)
Socket命令 -> 有界任务队列 -> worker -> eventfd -> epoll处理结果
单调时钟 -> timerfd -----------------------> epoll
INT/TERM待决 -> signalfd -------------------> 停止/回收
```

先创建线程再屏蔽主线程信号并不能屏蔽所有已有线程。退出时停止任务源、唤醒等待者、join工作线程，最后关闭仍可能被工作线程写入的eventfd。计时使用CLOCK_MONOTONIC避免墙钟调整影响期限。[eventfd(2)](https://man7.org/linux/man-pages/man2/eventfd.2.html)、[timerfd_create(2)](https://man7.org/linux/man-pages/man2/timerfd_create.2.html)、[signalfd(2)](https://man7.org/linux/man-pages/man2/signalfd.2.html)。这些都是Linux专有接口。
