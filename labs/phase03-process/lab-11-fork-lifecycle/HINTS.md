# 三级提示

<details><summary>Level 1：先区分哪些状态复制，哪些内核对象共享</summary>
画出每个进程的 FD 表和 open file description 引用。普通变量的值只能经 IPC 返回，不能期待父进程读到子进程对副本的修改。</details>

<details><summary>Level 2：用令牌约束观察顺序</summary>
先验证参数并建立资源表，再创建子进程。每个子进程等待自己的许可；完成一个字节和结果消息后退出。父进程按顺序收集并在退出路径遍历 PID 表。创建失败时进入单独清理状态。</details>

<details><summary>Level 3：局部 API 语义</summary>
`pid_t child = fork();` 的三类返回分支必须互斥。只在 `waitpid(child, &status, 0)` 成功后检查 `WIFEXITED(status)`；EINTR 重试不应重复 fork。一次成功 read 仍可能小于结构体字节数。</details>
