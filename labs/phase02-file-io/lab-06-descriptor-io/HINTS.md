# 三级提示

先尝试独立分析，每次只展开需要的一层。

<details>
<summary>Level 1</summary>

画出fd表到open file description再到inode的关系。

</details>

<details>
<summary>Level 2</summary>

解析参数后建立单一清理路径；区分已写偏移、剩余字节与目标读长度。

</details>

<details>
<summary>Level 3</summary>

检查 `read` 的三类返回；`errno == EINTR` 只允许重试尚未提交的操作，不提供完整循环。

</details>
