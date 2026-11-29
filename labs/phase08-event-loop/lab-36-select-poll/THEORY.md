# 原理与工程边界

POSIX select/poll 报告当前哪些操作可以尝试而不阻塞，不保证一次读取就是完整消息。select 每次调用会更新传入集合，因此调用者重建工作集合；fd 必须小于 FD_SETSIZE，不能直接越界 FD_SET。poll 使用数组并返回各元素 revents，要区分 POLLIN、POLLHUP、POLLERR 和 POLLNVAL。

```text
重建关注集合 -> 等待就绪 -> 接受新连接/处理可读写 -> 保存剩余数据 -> 删除关闭连接
                        EINTR -> 检查退出条件后重新等待
```

客户端已半关闭时，可能同时有可读数据和挂断状态；先处理约定的剩余输入/输出，不能看到 HUP 就丢弃数据。慢连接不应阻塞整个循环，监听及客户端都使用非阻塞策略，并为待发送数据保留偏移及上限。工程场景是小规模多连接服务，select 的集合表示上限与 poll 每轮扫描代价是设计限制。[select(2)](https://man7.org/linux/man-pages/man2/select.2.html)、[poll(2)](https://man7.org/linux/man-pages/man2/poll.2.html)，查询 man 2 select、man 2 poll。
