# 三级提示

<details><summary>Level1：先区分传输与应用保证</summary>
把单个数据报接收、ID匹配、超时预算和结果交付分别画出；思考超时是否能证明服务端未执行。</details>
<details><summary>Level2：有限尝试和固定deadline</summary>
发送一次后等待当前ID，收到无关数据报继续等原期限。到期才增加尝试数；所有尝试结束报告TIMEOUT。服务先检查MSG_TRUNC再解读ID。</details>
<details><summary>Level3：局部API</summary>
recvmsg完成后检查`msg.msg_flags & MSG_TRUNC`。接收长度小于4时不能读取uint32。sendto返回值需与整个数据报长度相等，不能把短数据报当作可继续发送的字节流。</details>
