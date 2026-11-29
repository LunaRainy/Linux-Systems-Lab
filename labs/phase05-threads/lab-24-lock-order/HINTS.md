# 按需提示

<details>
<summary>Level 1</summary>

从等待图找环，区分线程没有运行与线程运行但没有业务进展。先保留全部栈证据。

</details>

<details>
<summary>Level 2</summary>

为账户定义稳定序号；无论转账方向，都先获取较小序号锁，再获取较大序号锁。验证余额和溢出后作为一个事务更新，最后释放。

</details>

<details>
<summary>Level 3</summary>

GDB局部调查命令：`info threads`、`thread apply all bt`。看到pthread_mutex_lock栈后回到调用者确定当前持有什么锁，不能仅凭栈顶推断根因。

</details>
