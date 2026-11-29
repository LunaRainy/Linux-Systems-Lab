# 三级提示

<details>
<summary>Level 1</summary>

ET handler返回时若内核仍可读，将来靠什么状态变化再唤醒？

</details>

<details>
<summary>Level 2</summary>

把传输偏移与帧解析偏移分开。输出队列空时撤销EPOLLOUT；遍历返回事件时先验证连接还活着。

</details>

<details>
<summary>Level 3</summary>

`fcntl(fd, F_GETFL)`取旧标志，`F_SETFL`时保留旧标志并加入O_NONBLOCK；recv返回-1且errno为EAGAIN/EWOULDBLOCK时才结束本轮读取。

</details>
