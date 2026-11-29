# 可验证任务与接口合同

实现 `lab22 MODE THREADS ITERATIONS`，MODE=mutex/atomic，THREADS=1～32，每线程ITERATIONS=0～1000000，总递增次数不得超过8000000。输出JSON {mode,counter,expected,threads_joined}，counter与expected必须精确等于乘积，threads_joined等于THREADS。mutex模式用普通uint64_t加pthread_mutex_t；atomic模式用C stdatomic.h原子整数。禁止volatile同步、禁止将锁外的普通读当成观察计数器的安全方法。

至少运行8线程各100000次递增，并分别通过ASan/UBSan和可用环境下TSan。错误参数退出2/仅stderr，线程/同步/输出错误退出1，成功0。不能让工作线程直接printf形成隐含串行化；汇总在全部join之后。计数上限使测试有限且防止乘法溢出。

接口 `int lab22_count(enum lab22_mode,size_t,size_t,uint64_t*)`，输出借用且只在成功时写入；内部持有并回收线程与互斥资源。invalid参数返回-1/EINVAL。故意不安全版本在阶段debug-case/race.c中，学习者需观察并分析；正常可执行程序拒绝unsafe模式，避免误把未定义行为当作生产方案。
