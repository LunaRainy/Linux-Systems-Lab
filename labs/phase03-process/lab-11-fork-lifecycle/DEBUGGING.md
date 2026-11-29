# 调试训练

先运行 Phase 03 的 [有界故障案例](../debug-case/README.md)，记录观察和证据，不直接查看他人的根因结论。

本实验可用 `strace -ff -e trace=process,read,write,close,lseek ./build/debug/bin/lab11 --children 3 --output /tmp/lsl11-new-file` 跟踪。输出路径须不存在且由本人本次创建。GDB 用 `set follow-fork-mode child`、`set detach-on-fork off`、`info inferiors`。若阻塞，先画仍持有管道写端的进程，不先添加 sleep。

修复验收：顺序字节正确、父值保持 7、PID 互异、故障注入不留输出文件或子进程、全部验收通过。报告区分现象、假设、反证、根因和修复验证。
