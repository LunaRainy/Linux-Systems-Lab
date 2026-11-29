# 三级提示

先尝试独立分析，每次只展开需要的一层。

<details>
<summary>Level 1</summary>

先画出临时文件、目标名字、父目录三个资源的生命周期。

</details>

<details>
<summary>Level 2</summary>

每个checkpoint只在对应操作成功后发布；错误时保留最初errno，再执行清理。

</details>

<details>
<summary>Level 3</summary>

`mkstemp` 修改可写名字模板；目录可用 `open(parent, O_RDONLY | O_DIRECTORY)`（Linux）获得同步fd。

</details>
