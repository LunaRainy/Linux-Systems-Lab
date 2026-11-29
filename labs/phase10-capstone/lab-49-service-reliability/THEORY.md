# 原理与设计边界

可靠退出是状态机，不是收到信号直接exit。先停止产生新工作，再处理或取消已接受工作；结果队列、连接对象和通知fd的销毁顺序必须与worker生命周期一致。连接关闭只使句柄失效，不能让worker访问释放后的内存。

```text
RUNNING -> STOP_ACCEPTING -> DRAINING -> JOINING -> CLOSE_RESOURCES -> STOPPED
              截止期限 -> 明确超时/丢弃策略 ------------^
```

统计值必须与定义的状态转移关联，否则“accepted=completed+failed+timeout+pending”可能失真。STATS本身是否计任务、字节是否包含头部、查询响应是否已计入，都应先定义再测试。进程退出自动回收fd不能替代程序正常join/释放检查。[signal-safety(7)](https://man7.org/linux/man-pages/man7/signal-safety.7.html)、[close(2)](https://man7.org/linux/man-pages/man2/close.2.html)。
