# 分级诊断提示

<details>
<summary>Level 1</summary>

从信号、当前帧和调用者参数开始，分清访问点与最初传错对象的位置。

</details>

<details>
<summary>Level 2</summary>

保存最小参数；在调用边界设断点，检查argc/argv、对象范围和递归深度，再用条件断点或watchpoint验证来源。

</details>

<details>
<summary>Level 3</summary>

局部命令：`break evaluate`、`info args`、`bt 32`、`frame 1`、`x/16xb ADDRESS`。ADDRESS必须来自当前实际对象，不复制固定运行地址。

</details>
