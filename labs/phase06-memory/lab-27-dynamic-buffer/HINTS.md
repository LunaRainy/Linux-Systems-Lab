# 三级提示

逐层展开，不提供完整答案。

<details>
<summary>Level 1</summary>

写出0<=size<=capacity<=65536的不变量，给出每个命令的前置条件。

</details>

<details>
<summary>Level 2</summary>

先计算目标容量，再检查乘法，再尝试分配；成功后才修改拥有指针及容量。

</details>

<details>
<summary>Level 3</summary>

局部示意：`void *candidate = realloc(old, bytes);`，失败时old仍归原所有者；不要直接覆盖old。

</details>
