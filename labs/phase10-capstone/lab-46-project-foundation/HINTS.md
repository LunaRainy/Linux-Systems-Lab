# 三级提示

<details>
<summary>Level 1</summary>

先列出每个阶段可能失败的事件，确定失败前是否允许创建日志。

</details>

<details>
<summary>Level 2</summary>

把默认值、文件值、CLI覆盖依次组合到临时对象，最后一次验证成功后才发布和追加日志。

</details>

<details>
<summary>Level 3</summary>

strtol之后检查errno、结束指针及1～32范围；fclose可能报告迟到的写入失败，不能忽略。

</details>
