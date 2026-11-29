# 分级诊断提示

<details>
<summary>Level 1</summary>

把每个冲突访问、持锁及等待条件画在同一时序图中，避免只凭某次输出猜测竞争。

</details>

<details>
<summary>Level 2</summary>

用barrier/信号量控制触发点；GDB收集所有线程栈，TSan检查冲突访问，ASan检查参数寿命。只改一个同步假设后重新验证唯一ID账本及回收。

</details>

<details>
<summary>Level 3</summary>

`thread apply all bt`用于等待图；TSan报告中的两条访问栈要联系到同一对象。`FATAL: ThreadSanitizer`初始化失败不等于检测到数据竞争。

</details>
