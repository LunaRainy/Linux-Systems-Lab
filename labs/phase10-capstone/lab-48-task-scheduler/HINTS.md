# 三级提示

<details>
<summary>Level 1</summary>

先写出任务终态互斥关系和队列大小不变量，再考虑并行执行。

</details>

<details>
<summary>Level 2</summary>

reject模式用运行计数+条件变量等到W个worker持有任务后再填队列；关闭和启动失败也需唤醒所有等待谓词。

</details>

<details>
<summary>Level 3</summary>

pthread_create返回非零时该次线程没有创建成功，只join此前成功创建的线程；平方用uint64运算而非先做32位乘法再转换。

</details>
