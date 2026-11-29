# 按需提示

<details>
<summary>Level 1</summary>

分别定义入队成功、执行开始、执行结束、丢弃、清理和join的时刻，再讨论状态转变。

</details>

<details>
<summary>Level 2</summary>

worker在锁下取任务并更新running，解锁后运行回调和清理，再回锁更新统计。close改变状态并唤醒等待者，drain/discard分别处理尚未开始的任务。

</details>

<details>
<summary>Level 3</summary>

可用测试回调中的sem_post(started)/sem_wait(release)建立“一个worker已忙”的明确条件，再填满唯一队列槽。仅捕获EAGAIN不能证明正常负载都正确完成。

</details>
