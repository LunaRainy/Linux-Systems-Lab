# 三级提示

<details><summary>Level1：先回答当前缺多少字节</summary>
只需要Header累计字节数、合法Payload目标长度、Body累计字节数和错误态。长度0需要立即完成而非再等一次read。</details>
<details><summary>Level2：循环消费输入</summary>
每轮从当前片段取min(缺少字节,可用字节)，推进状态；完整帧交付后清空累计状态并继续处理片段剩余字节。EOF使用单独finish检查。</details>
<details><summary>Level3：局部编码</summary>
使用`uint32_t network; memcpy(&network, header, 4);`后再ntohl。先验证host_length≤65536，再做容量和长度加法。不要把malloc失败当空Payload成功。</details>
