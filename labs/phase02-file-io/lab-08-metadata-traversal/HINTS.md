# 三级提示

先尝试独立分析，每次只展开需要的一层。

<details>
<summary>Level 1</summary>

分别定义“列出一层”和“遍历一棵树”的所有权。

</details>

<details>
<summary>Level 2</summary>

每进入一个目录增加深度，退出时closedir；任何失败传递到最外层。

</details>

<details>
<summary>Level 3</summary>

`lstat` 保留末端链接；Linux `st_blocks * 512` 计算前应检查整数溢出。

</details>
