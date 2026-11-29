# 可验证任务与接口合同

实现 `lab25 run THREADS CAPACITY TASKS`，THREADS=1～32，CAPACITY=1～4096，TASKS=0～100000。命令行驱动使用阻塞提交和drain关闭，输出JSON {submitted,accepted,completed,rejected,discarded,joined,ids}；前3个数等于TASKS，rejected/discarded为0，joined=THREADS，ids是实际执行的任务编号数组，排序后精确等于0～TASKS-1。记录实际回调，不允许直接生成期待数组当结果。

通用模块接口见pool.h，必须实现非阻塞满队列拒绝、阻塞等待、两种关闭策略、重复close、统计及所有权。job入队成功后转交给pool；拒绝不调用destroy；执行或丢弃后destroy恰好一次。函数返回0成功或-1/errno，非阻塞满队列EAGAIN，关闭后EPIPE；无效参数EINVAL。统计计数必须防止溢出；回调不应逃逸异常或永久阻塞，线程池不强行取消它。

成功命令退出0，用法2，资源/同步/输出失败1。创建部分线程失败要停止并join已创建线程。close之后全部线程回收，未执行任务按策略处理。不得以单线程串行循环替代worker，工作回调不得持队列锁执行。

至少100000任务正确执行，1/32工作线程边界、容量1、确定性队列满及丢弃都要验证。API故障测试通过回调中的信号量握手控制，不靠sleep。TSan与ASan/UBSan分别运行；工具环境无法启动须记录原始限制，不能把它改成通过。

统计口径：accepted在入队成功时增加；queued是尚未取出的条目数；running从worker取出任务起到run和destroy均完成；completed在这两步完成后增加；discarded在关闭决定移除尚未开始条目时增加，其destroy仍必须在close返回前完成；rejected记录因满队列或关闭而拒绝的提交，语法无效调用不计。joined仅在pthread_join成功后增加。所有计数更新及快照受同一锁协议保护。快照应满足accepted=queued+running+completed+discarded；close成功后queued/running为0且joined等于创建的worker数。API长期使用达到计数上限时拒绝新任务并返回EOVERFLOW，不能无声回绕。

调用限制：close/destroy由外部拥有者调用；回调不得关闭或销毁自身pool，否则会尝试等待自身。回调向同一pool递归提交时只能选择非阻塞并处理拒绝，不能在所有worker占满时阻塞等待自己才能释放的队列容量。重复close指外部调用者在前次close返回后重复调用；并发close不在本实验合同内。
