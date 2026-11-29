# 三级提示

先尝试独立分析，每次只展开需要的一层。

<details>
<summary>Level 1</summary>

先决定目标覆盖政策，再设计数据路径。

</details>

<details>
<summary>Level 2</summary>

分离“参数校验”“获得资源”“验证对象”“搬运数据”“清理”状态。

</details>

<details>
<summary>Level 3</summary>

`O_CREAT | O_EXCL` 对默认不覆盖很有用；同一对象比较 `st_dev` 与 `st_ino`。

</details>
