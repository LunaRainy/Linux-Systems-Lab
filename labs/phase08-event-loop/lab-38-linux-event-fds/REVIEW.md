# 知识检查

1. worker在主线程设置掩码前创建会造成什么信号递送风险？
2. eventfd读到5能否证明恰好发生5次epoll通知？
3. timerfd一次读到3时只给计数器加1会怎样？
4. 退出时先close eventfd再join worker有什么fd复用风险？

由学习者确认理解，工具不推断已经掌握。
