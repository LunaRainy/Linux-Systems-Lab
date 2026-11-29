# 任务与可量化验收

实现 `lab48 --workers W --capacity Q --jobs N --mode drain|reject|timeout --delay-ms D --timeout-ms T [--fail-thread K]`。W=1～32,Q=1～128,N=0～100000,D=0～2000ms,T=1～5000ms。任务ID为0～N-1，正常结果为uint64的ID平方。队列、任务状态和关闭策略由学习者实现，不依赖已完成的其他实验源码。

drain模式满队列时提交方等待，全部ID接受并完成。reject模式用明确的启动/放行条件控制：先让W个worker各持有一个任务并停在门闩，再填Q个槽位，其余拒绝，最后放行；若N不足则接受全部。禁止用sleep猜测队列已满。timeout模式使用协作期限或结果丢弃，D>T时每个已接受任务恰好标记一次超时，不返回成功结果。

成功输出一行JSON：accepted_ids、completed_ids、rejected_ids、timed_out_ids、results([{id,value}])、max_queue_depth、workers_joined。顺序可不同，但每类ID不能重复，结果与状态一致。N=0须唤醒并join所有等待worker。--fail-thread K在第K次创建线程时受控模拟EAGAIN，回收已创建线程/同步资源，返回3，stderr含THREAD_CREATE且stdout无正常JSON。其他配置错误返回2。

验收包括100000任务无遗漏重复且平方不溢出、确定性满队列拒绝、超时单终态、空队列关闭、非法worker数和部分启动失败回滚。正常测试限45秒，最多32worker、128排队任务；输出≤16MiB。工作线程不得使用不受控的强制终止方式。
