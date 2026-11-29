# 可验证任务与接口合同

实现 `lab23 PRODUCERS CONSUMERS CAPACITY TASKS [--close-after N]`。生产者/消费者各1～16，容量1～4096，任务0～1000000。任务编号属于[0,TASKS)，每次接受一个编号。正常模式所有TASKS均接受并消费；可选close-after在恰好接受N条后关闭，N=0～TASKS，之后唤醒所有等待者并拒绝新push。已接受任务必须排空，不因关闭丢弃。

输出JSON {accepted,consumed,closed,waiting_threads,ids}，ids为实际消费编号数组，顺序不强制；必须唯一且在输入范围内，长度与accepted/consumed一致，closed=true，waiting_threads=0。输出账本不属于队列本体，可在驱动中独立有界分配；不能在队列内部无限缓存任务。正常程序不输出伪造的预期ID，应记录实际pop所得编号。

成功0、用法2、同步/分配/输出失败1。接口见queue.h：push/pop阻塞，pop返回1表示得到元素、0表示关闭且排空、-1表示错误；push关闭后-1/EPIPE；close可重复。所有条件变量等待用while，close broadcast两类等待。destroy仅在所有调用者结束后，回收全部资源。禁止以sleep重试队列、使用忙轮询或把volatile当同步；测试程序用信号量协调，不靠随机概率。

至少验证100000个唯一任务，队列容量1，以及空任务和提前关闭场景。ASan/UBSan及可用环境下TSan均适用。

create容量越界返回NULL/EINVAL；push/pop/close的queue为NULL，或pop的out为NULL，均返回-1/EINVAL且不消耗队列元素。destroy(NULL)允许。统计waiting_threads由驱动在所有线程退出后报告，不以某次瞬时条件变量等待者数量作正确性证明。
