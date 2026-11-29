# 三级提示

<details>
<summary>Level 1</summary>

先写下队列不变量：空位+已用+正在转移的槽位怎样等于容量？

</details>

<details>
<summary>Level 2</summary>

把输入范围验证、资源初始化、传输、关闭、回收分成阶段。设计消费者能识别的关闭状态，不能用睡眠推测生产已结束。

</details>

<details>
<summary>Level 3</summary>

`mq_open(name, O_CREAT|O_EXCL|O_RDWR, 0600, &attr)` 的 attr 要设置 mq_maxmsg 和 mq_msgsize；mq_receive 的缓冲必须至少为消息最大大小。

</details>
