# 三级提示

逐层展开，不提供完整答案。

<details>
<summary>Level 1</summary>

先定义对象与映射的包含关系，而不是猜测固定地址大小。

</details>

<details>
<summary>Level 2</summary>

获得对象后采样maps并输出，最后按逆序释放；解析十六进制区间时检查溢出。

</details>

<details>
<summary>Level 3</summary>

`sysconf(_SC_PAGESIZE)` 获得页大小；匿名mmap失败是MAP_FAILED，不是NULL。

</details>
