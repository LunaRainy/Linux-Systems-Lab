# 三级提示

<details>
<summary>Level 1</summary>

先画出 fork 后每个进程拥有的读写端。哪个描述符会阻止 EOF？

</details>

<details>
<summary>Level 2</summary>

父端读输入、写 IPC；子端读 IPC、写输出。每次关闭无用端后再进入传输循环，所有路径最终 waitpid。

</details>

<details>
<summary>Level 3</summary>

局部接口：`pipe(fd)` 成功后 `fd[0]` 用于读、`fd[1]` 用于写；`mkfifo(path, 0600)` 遇到 EEXIST 不能先 unlink 再重试。

</details>
