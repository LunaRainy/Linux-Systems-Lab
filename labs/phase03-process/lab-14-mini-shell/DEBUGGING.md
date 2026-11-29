# Shell 管道与中断调查

先单独验证每段命令，再用 `strace -ff -e trace=process,pipe,dup2,close,read,write` 画出全部管道端。挂起时查看谁仍拥有写端，而不是先延长超时。

Ctrl+C 验证须等待前台程序明确READY，再向本次Shell PID发SIGINT；检查前台退出、Shell继续、下一条命令执行及子进程回收。不要向终端或任意进程组发送实验外信号。阶段案例见 [有界故障](../debug-case/README.md)。修复后完成多段pipeline、重定向、后台wait及SIGINT全部验收。
