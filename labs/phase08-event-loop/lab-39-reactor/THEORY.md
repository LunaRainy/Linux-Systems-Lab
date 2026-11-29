# 原理与工程边界

Reactor把就绪发现和处理分开，但没有自动解决对象生命周期。EventLoop是连接与fd唯一所有者；worker只携带连接句柄(fd+generation)、请求ID及独立数据副本。跨线程结果先返回TaskQueue，再由eventfd唤醒loop；loop验证代际后才发送，否则丢弃过期结果。

```text
Acceptor -> Connection(key,generation) -> Handler -> TaskQueue -> worker
                                           ^                   |
loop验证key <- eventfd唤醒 <- 有界结果队列 <---------------------+
连接关闭: 注销事件 -> 使key失效 -> 释放fd/缓冲；旧任务只剩数据副本
```

Timer归事件循环维护，取消与触发有明确状态；不能让回调捕获已释放Connection裸指针。关闭期间禁止新提交、回收worker、排空结果、清理loop源。封装的价值是明确职责，不是用大量宏隐藏epoll语义。资料：[epoll(7)](https://man7.org/linux/man-pages/man7/epoll.7.html)、[eventfd(2)](https://man7.org/linux/man-pages/man2/eventfd.2.html)，查询man 2 close了解fd复用边界。
