# 分级诊断提示

<details>
<summary>Level 1</summary>

先核对输入、工作量和checksum，再选择能区分CPU、系统调用、分配、锁、缓存或等待的观测。

</details>

<details>
<summary>Level 2</summary>

固定Release配置；每组保留5次原始值及中位数。比较strace实际read计数证明特定批量读取优化，而不是预设所有优化都应更快。

</details>

<details>
<summary>Level 3</summary>

可用环境中执行`perf stat -- ./program ...`；权限或硬件计数器不可用时记录原始限制。不要修改宿主权限配置或伪造计数器数据。

</details>
