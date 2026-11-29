# 三级提示

<details><summary>Level 1：先画资源图</summary>
画三段管道时每个进程应保留的读写端，再解释谁拥有解析后的argv以及后台任务表。</details>
<details><summary>Level 2：把解析、准备、执行、回收分开</summary>
完整检查一行语法后才创建资源；内建改变当前Shell。外部命令先准备全部pipe再fork，父进程关闭副本；前台等待与后台表使用独立状态，错误路径也回收已创建对象。</details>
<details><summary>Level 3：局部 API</summary>
`dup2(input_fd, STDIN_FILENO)` 成功后若两者不同，可关闭原input_fd。每个子进程在exec前关闭其他pipe端。`waitpid(-1, &status, WNOHANG)` 每次只处理一个已退出子进程，需要循环到无可回收项；0并不表示全部结束。</details>
