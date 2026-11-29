# 三级提示

逐层展开，不提供完整答案。

<details>
<summary>Level 1</summary>

区分用户请求区间、页对齐文件区间和进程虚拟区间。

</details>

<details>
<summary>Level 2</summary>

每次计算剩余长度和当前窗口，处理上一个映射后再建立下一个。

</details>

<details>
<summary>Level 3</summary>

`offset % page_size` 是前导差值；检查 `mmap(...) == MAP_FAILED`，不能用NULL判断。

</details>
