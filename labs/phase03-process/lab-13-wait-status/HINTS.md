# 三级提示

<details><summary>Level 1：状态不是退出码</summary>
把“仍运行”“退出但可等待”“已经回收”分开，指出每个状态可调用什么宏。</details>
<details><summary>Level 2：由父进程产生结果记录</summary>
先解析全部任务，逐任务创建子进程。父进程仅在成功等待后解码，累计回收数；结束时用 ECHILD 检查没有可等待子进程。错误路径必须继续处理已创建对象。</details>
<details><summary>Level 3：局部检查顺序</summary>
`if (WIFEXITED(status))` 分支内才能使用 `WEXITSTATUS(status)`；另一个互斥分支用 WIFSIGNALED/WTERMSIG。`waitpid(..., WNOHANG)==0` 不是 ECHILD。</details>
