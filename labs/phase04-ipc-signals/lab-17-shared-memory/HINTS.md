# 三级提示

<details>
<summary>Level 1</summary>

将命名对象、映射、同步对象、接收进程分别列出，明确创建者和最后使用者。

</details>

<details>
<summary>Level 2</summary>

先验证输入大小并创建对象，完成布局初始化后再 exec。数据发布与消费确认使用两个方向的同步状态，所有等待有期限。

</details>

<details>
<summary>Level 3</summary>

`sem_init(&shared->ready, 1, 0)` 的第二参数表示进程共享；该 sem_t 必须在共享映射内。这里只是局部 API，完整退出协议由你设计。

</details>
