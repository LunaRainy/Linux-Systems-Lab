# 按需提示

<details>
<summary>Level 1: 分析方向</summary>

把“声明够不够编译”和“定义够不够链接”作为两个独立问题。观察 main.o 与 transform.o 的符号表。

</details>

<details>
<summary>Level 2: 实现步骤</summary>

先确定头文件的原型，再分别编译两个 .c。main 负责验证和 I/O，transform 负责计算。人工比较 -E、-S、-c 的输出格式，不凭文件扩展名推断内容。

</details>

<details>
<summary>Level 3: 关键接口片段</summary>

`gcc -c ... -o main.o` 不解析所有外部函数。随后单独运行 `gcc main.o -o incomplete`，记录链接器诊断，再加入另一个对象。不要把故障诊断复制成预设结果。

</details>
