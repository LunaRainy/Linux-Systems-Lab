# 按需提示

<details>
<summary>Level 1: 分析方向</summary>

先将文件视为有限字节数组，再解释字段。不要把节偏移、虚拟地址和 maps 中的运行时地址混为一谈。

</details>

<details>
<summary>Level 2: 实现步骤</summary>

先读固定头并验证标识，再验证表范围，然后读取程序头/节头和节名字符串表。先积累完整结果，最后一次输出 JSON；错误路径统一释放自己拥有的资源。

</details>

<details>
<summary>Level 3: 关键接口片段</summary>

验证表区间可先判断 `count > (file_size - offset) / entry_size`，前提是 offset<=file_size 且 entry_size>0。这个局部检查避免直接计算 count*entry_size 导致溢出。

</details>
