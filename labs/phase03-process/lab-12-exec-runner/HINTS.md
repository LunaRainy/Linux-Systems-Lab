# 三级提示

<details><summary>Level 1：谁是执行器，谁是新映像？</summary>
先写出 fork 的父子路径及各自返回位置；再考虑失败时子进程如何退出，父进程如何得知状态。</details>
<details><summary>Level 2：分开三个错误域</summary>
参数检查在创建前完成；子进程独立设置描述符标志再 exec；父进程只负责有界等待和状态映射。不要在错误处理时再次创建子进程。</details>
<details><summary>Level 3：局部 API</summary>
`execvp(argv[0], argv)` 的 argv 末项必须是 NULL；它返回后应立即保存 errno 再产生诊断。`fcntl(fd, F_GETFD)` 与 `F_SETFD, old | FD_CLOEXEC` 操作的是描述符标志，不是文件状态标志。</details>
