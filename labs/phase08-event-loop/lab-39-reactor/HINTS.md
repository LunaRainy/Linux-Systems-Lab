# 三级提示

<details>
<summary>Level 1</summary>

写出每个模块拥有的资源，并用箭头标明数据复制或所有权移动。

</details>

<details>
<summary>Level 2</summary>

连接句柄包含fd和generation；每次关闭使代际失效。worker结果进入loop后先查句柄，再处理输出。BARRIER只在完成结果都已处理后确认。

</details>

<details>
<summary>Level 3</summary>

可以定义`struct connection_key { int fd; uint64_t generation; };`。它是身份标识，不授予worker访问连接对象的权利。

</details>
