# 三级提示

先尝试独立分析，每次只展开需要的一层。

<details>
<summary>Level 1</summary>

先使三条路径计算出完全相同的bytes与checksum，再比较性能。

</details>

<details>
<summary>Level 2</summary>

统一测量窗口，明确EOF调用是否计入calls，零字节文件仍应有一次读取。

</details>

<details>
<summary>Level 3</summary>

`clock_gettime(CLOCK_MONOTONIC, &ts)` 测墙钟；差值要处理纳秒借位，不能使用系统日历时间。

</details>
