# 有界通信的同步责任

POSIX 信号量维护非负计数，wait 在无 token 时阻塞，post 交出 token；它不自动保护环形队列中的多个字段。生产者领取空位后写入，消费者领取元素后读取，索引和共享计数需有清晰同步规则。EINTR 要按接口重新检查状态，不能丢失已领取的 token。

```text
空位 -> 生产者占用 -> 写槽位 -> 发布元素 -> 消费者占用 -> 释放空位
       数据所有权随状态转移，关闭也是协议的一部分。
```

POSIX mq 在内核中保存消息边界和优先级。高优先级消息可能越过低优先级消息；同优先级按顺序取出。容量和消息大小在创建时受内核及用户资源限制，不能修改全局限制来使实验成功。mq_close 释放本进程描述符，mq_unlink 删除名字，二者不可互换。

本任务用相同 ID 序列比较共享队列和内核消息队列，不将一次快慢结果推广。Linux /dev/mqueue 是可选的检查入口，协议不应依赖它存在。[sem_overview(7)](https://man7.org/linux/man-pages/man7/sem_overview.7.html)、[mq_overview(7)](https://man7.org/linux/man-pages/man7/mq_overview.7.html)，查询 `man 3 mq_open`、`man 3 mq_receive`。
