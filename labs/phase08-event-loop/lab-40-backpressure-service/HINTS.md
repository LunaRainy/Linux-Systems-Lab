# 三级提示

<details>
<summary>Level 1</summary>

先列出每种资源的上限，以及“已接受”的唯一状态转换。

</details>

<details>
<summary>Level 2</summary>

用单调期限标记任务，loop统一发结果并判定是否过期；worker用代际句柄和数据副本。STATS不可排进已经满的工作队列。

</details>

<details>
<summary>Level 3</summary>

入队成功后才增加accepted；队列满返回BUSY但不增加accepted。任务TIMEOUT后到达的成功结果必须丢弃，不能再次发送。

</details>
