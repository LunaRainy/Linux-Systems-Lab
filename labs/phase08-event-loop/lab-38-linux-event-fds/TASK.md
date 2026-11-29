# 实验输入输出与验收合同

实现 `lab38 --port 0 --tick-ms 25`，回环监听，就绪输出`READY PORT\n`。tick-ms合法范围1～1000，建立1个工作线程；所有线程创建前屏蔽SIGINT/SIGTERM，将Socket、timerfd、eventfd、signalfd统一注册epoll。/proc中每个线程的SigBlk均应包含INT/TERM。

本实验只用有界ASCII行协议(每行≤128字节)：`PING\n`返回`PONG\n`；`WAKE N\n`(N=1～1000)提交N个简单工作，全部完成后返回`DONE N\n`；`TICKS N\n`(N=1～100)等待该命令后至少N次timer到期，返回`TICKS K\n`，K≥N。非法参数行返回`ERR range\n`，连接继续可用。结果通过eventfd唤醒主循环发送，工作线程不直接访问连接指针。

最多32连接、任务队列1024、每连接缓冲4KiB；SIGTERM/SIGINT通过signalfd触发停止，在3秒内join工作线程、关闭全部fd、返回0。timer计数按读取的uint64累计，不按read调用数累计；eventfd也不能按事件次数当任务数。验收分别验证继承掩码、worker通知、定时器与Socket并行、信号退出、非法行与非法配置。

公共接口见include/lab.h，所有入参数据借用；内部获得的fd、缓冲、线程归实现负责释放。成功0、受控错误非零、未实现77。完成条件还包括知识检查、调试训练和学习者报告。
