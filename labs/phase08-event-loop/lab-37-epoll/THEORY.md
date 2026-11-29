# 原理与工程边界

epoll 是Linux就绪通知接口。LT在条件持续满足时可继续报告；ET依靠状态变化，因此非阻塞handler必须持续读/写到EAGAIN，保存未完成帧及输出偏移。只读一次可能留下内核缓冲的数据，却收不到新的边缘。

```text
事件 -> 验证连接代际 -> 循环recv直到EAGAIN -> 帧解析 -> 有界输出
                                   EOF -> 处理剩余输出 -> DEL/close
可写事件 -> 循环send直到EAGAIN或队列空 -> 重新调整关注的事件
```

EPOLLERR/HUP/RDHUP不应绕过资源生命周期。fd数字可复用，已排队事件可能包含旧连接身份；注册数据使用稳定对象或代际句柄，释放策略确保本轮事件不悬空。不要持续监听无待发送数据的EPOLLOUT制造忙循环。EINTR时重新检查退出条件。[epoll(7)](https://man7.org/linux/man-pages/man7/epoll.7.html)，查询man 2 epoll_ctl、man 2 epoll_wait、man 2 fcntl。该接口不属于POSIX。
