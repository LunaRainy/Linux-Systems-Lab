# 按需提示

<details>
<summary>Level 1: 分析方向</summary>

先写出“尚未出现 name / 已出现 name”的状态，区分缺少参数与空字符串参数。输入验证完成后再输出。

</details>

<details>
<summary>Level 2: 实现步骤</summary>

遍历 argv，选项消耗 1 或 2 个元素。把是否出现过选项与选项值分开保存。数字解析检查 endptr、errno 和范围，最后生成输出。

</details>

<details>
<summary>Level 3: 关键接口片段</summary>

局部数字检查可以从 `errno = 0; char *end; long n = strtol(text, &end, 10);` 开始；随后同时验证未消费字符、范围及 errno。这只是一个检查点，不是完整解析器。

</details>
