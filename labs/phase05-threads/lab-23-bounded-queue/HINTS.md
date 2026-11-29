# 按需提示

<details>
<summary>Level 1</summary>

把队列的“是否能继续”写成谓词，通知只是促使等待者重新检查谓词。

</details>

<details>
<summary>Level 2</summary>

在同一锁下更新size/head/tail/closed。push等待“未满或已关闭”，pop等待“非空或已关闭”。关闭后先排空，再返回结束；最后由调用者join并销毁。

</details>

<details>
<summary>Level 3</summary>

局部等待形式：`while (size == 0 && !closed) pthread_cond_wait(&not_empty, &mutex);`。实际实现必须检查pthread错误，并在返回后重新判断closed与size。

</details>
