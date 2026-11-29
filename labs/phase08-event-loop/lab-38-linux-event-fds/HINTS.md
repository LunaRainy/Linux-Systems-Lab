# 三级提示

<details>
<summary>Level 1</summary>

先区分“通知有工作”和“工作本身”。eventfd数值与队列元素不应混为一谈。

</details>

<details>
<summary>Level 2</summary>

主线程设置掩码后再创建worker。worker把完成结果放回有界队列，eventfd只负责唤醒事件循环；timerfd用单调时钟。

</details>

<details>
<summary>Level 3</summary>

`read(timer_fd, &expirations, sizeof expirations)`需要64位变量并检查完整8字节结果；signalfd读取struct signalfd_siginfo，不使用printf信号处理函数。

</details>
