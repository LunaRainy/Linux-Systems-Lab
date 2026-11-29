# 架构、状态机及资源所有权

```mermaid
flowchart TD
  A[Loopback acceptor] --> L[epoll event loop]
  L --> P[Incremental parser]
  P --> Q[Bounded task queue]
  Q --> W[Fixed workers]
  W --> R[Bounded result queue]
  R --> N[eventfd notification]
  N --> L
  L --> O[Ordered bounded output]
```

事件循环唯一拥有监听Socket、epoll、连接记录、收发缓冲和定时器。每个连接用slot+generation标识，不把FD整数或连接裸指针跨线程共享。FD可能被内核复用，旧事件和晚到结果必须校验代次；计数溢出时拒绝复用而非错误匹配。

任务成功入队才转移Payload所有权，队列满时仍由提交者释放。worker从队列取得任务，产生独立拥有的结果，再经有界结果队列+eventfd唤醒事件循环；worker不得send/close连接，也不访问可能被loop释放的Connection。loop消费结果后检查key、序号与期限，再提交响应并释放结果；连接已关闭或结果过期则释放并丢弃。

```mermaid
stateDiagram-v2
  [*] --> Accepted: enqueue succeeds
  Accepted --> Running: worker takes ownership
  Running --> Settled: OK or INTERNAL
  Accepted --> Expired: monotonic deadline
  Running --> Expired: monotonic deadline
  Expired --> DiscardLateResult: worker eventually cooperates/finishes
  Settled --> [*]
  DiscardLateResult --> [*]
```

超时只产生一个终态响应，不能假定安全强杀任意线程。支持的计算均按有界Payload处理；定期协作检查或完成后丢弃结果即可。worker关闭时唤醒条件变量、停止接受、按约定排空或取消未开始任务，最终join所有成功创建线程。pthread函数返回错误号的约定与设置errno的系统调用不同。

每连接接收/发送缓冲达到上限时，明确暂停读兴趣或拒绝并关闭；不得无限追加。EPOLLET必须读取/写入到EAGAIN，EINTR重试且不丢偏移；EPOLLERR/HUP/RDHUP与剩余待发送数据的处理应写入学习者设计报告。事件就绪不保证下一次操作永远成功。

SIGTERM策略：在创建worker前确定相关信号屏蔽；主循环接收退出通知后停止accept/提交新工作，唤醒测试barrier和worker，尽量排空已接受任务并发送响应。宽限期后丢弃尚未开始任务或关闭滞留连接，记录其终态。所有计算本身须有界，不能让无法安全取消的无限任务阻止join。最终关闭所有连接、内部FD和命名测试Socket，再退出0。不得仅发送信号就释放仍在使用的对象。

## 模块实现边界

config.c与log.c是完成的公共基础设施。core.c中的每个ENOSYS实现都是安全骨架，由学习者逐步拆分成parser、connection、pool、dispatcher、server等独立模块并增加核心单元测试。创建、销毁、提交和结果取回接口也应按所有权补充；骨架不会替学习者选择内部数据结构或提供完整并发实现。

参考：[epoll(7)](https://man7.org/linux/man-pages/man7/epoll.7.html)、[eventfd(2)](https://man7.org/linux/man-pages/man2/eventfd.2.html)、[signal-safety(7)](https://man7.org/linux/man-pages/man7/signal-safety.7.html)。查询`man 7 epoll`、`man 2 eventfd`、`man 7 signal-safety`。这是Linux工程架构，不能称为ISO C标准提供的服务模型。
