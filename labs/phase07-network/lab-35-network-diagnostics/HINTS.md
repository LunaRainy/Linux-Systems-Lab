# 三级提示

<details><summary>Level1：先定义证据</summary>
为拒绝、半关闭、复位和背压分别列出能支持或反驳它们的系统调用返回；相同的非零退出不能区分网络根因。</details>
<details><summary>Level2：构造受控对端</summary>
bind端口0后保留FD，用管道传实际端口与阶段令牌。每种探针设置自己的Socket条件，遇到目标事件即停止并回收，不用sleep延长窗口。</details>
<details><summary>Level3：局部API</summary>
SO_LINGER的`struct linger {1,0}`用于本实验构造RST；只能在自己的Socket上设置。非阻塞send的EAGAIN表示当前不能继续，记录已接受字节数后清理；不要无限重试。</details>
