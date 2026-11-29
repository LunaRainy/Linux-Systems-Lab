# 三级提示

逐层展开，不提供完整答案。

<details>
<summary>Level 1</summary>

先画出32字节头、16对齐payload、余下空间的布局，定义块长是否含头。

</details>

<details>
<summary>Level 2</summary>

维护物理块链和空闲状态；每次操作后检查覆盖区域总长度及不相交。

</details>

<details>
<summary>Level 3</summary>

舍入前检查 `size > SIZE_MAX - 15`；不在提示中提供完整分割/合并实现。

</details>
