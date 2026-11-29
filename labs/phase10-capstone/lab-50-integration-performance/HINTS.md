# 三级提示

<details>
<summary>Level 1</summary>

先定义请求总数、成功样本数和失败数关系，空成功集的百分位不要伪造为0。

</details>

<details>
<summary>Level 2</summary>

验证输入后用独立数组排序，按nearest-rank选择元素；累计和检查溢出/非有限值，错误时不发布半份报告。

</details>

<details>
<summary>Level 3</summary>

ceil(0.95*n)按1起始索引定义，转成C数组下标时减1；n=0必须走显式分支，不访问数组。

</details>
