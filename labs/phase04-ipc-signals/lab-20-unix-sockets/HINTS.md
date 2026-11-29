# 三级提示

<details>
<summary>Level 1</summary>

分别画出每连接接收状态和服务退出状态，谁拥有每个fd和pathname？

</details>

<details>
<summary>Level 2</summary>

头部和body分别保存已收偏移；发送也保存偏移。使用有界工作线程或就绪循环，让慢连接不阻塞其他连接。

</details>

<details>
<summary>Level 3</summary>

局部边界校验：读取完整 uint32 长度后调用 ntohl，再判断是否大于65536；合法零长度帧仍需发送4字节响应头。

</details>
