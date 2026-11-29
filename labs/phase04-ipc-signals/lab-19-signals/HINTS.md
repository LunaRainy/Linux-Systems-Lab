# 三级提示

<details>
<summary>Level 1</summary>

先找出异步处理与主流程间唯一需要传达的状态，处理函数越小越容易验证。

</details>

<details>
<summary>Level 2</summary>

在发布 READY 之前完成处理动作。阻塞相关信号后检查标志，通过 sigsuspend 原子地解除屏蔽并等待，醒来再次检查。

</details>

<details>
<summary>Level 3</summary>

局部声明可以是 `static volatile sig_atomic_t stop_requested;`；SIGCHLD 的资源回收放在主流程，使用 waitpid 返回值和状态宏，不能在处理函数打印日志。

</details>
