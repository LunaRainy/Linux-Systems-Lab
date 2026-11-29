# 三级提示

<details>
<summary>Level 1</summary>

先分别描述刚好停在header边界、body中间和完整帧后的状态。

</details>

<details>
<summary>Level 2</summary>

循环消费当前输入，头/体都有已收计数，完整帧后复位并继续处理剩余输入。EOF需要显式finish检查。

</details>

<details>
<summary>Level 3</summary>

可以memcpy到uint32_t再ntohl，避免对未对齐输入做uint32_t指针解引用；payload以长度处理。

</details>
