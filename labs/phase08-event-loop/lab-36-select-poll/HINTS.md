# 三级提示

<details>
<summary>Level 1</summary>

就绪表示可以尝试I/O，不表示一条消息完整。分别记录读状态与写状态。

</details>

<details>
<summary>Level 2</summary>

为select准备主集合和工作副本，为poll维护fd和revents。连接删除后避免数组移动使本轮事件跳过或操作错对象。

</details>

<details>
<summary>Level 3</summary>

`FD_ISSET(fd, &read_set)` 前确认fd在合法集合范围；`pollfd.revents & POLLIN` 与POLLHUP可能同时出现。

</details>
