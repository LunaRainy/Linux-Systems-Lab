# 定位 exec 失败

先记录错误属于参数检查、fork、fcntl 还是 exec。使用 `strace -f -e trace=process,fcntl ./build/debug/bin/lab12 -- /bin/echo hello`，确认成功替换后没有返回原子进程代码；GDB 的 `catch exec` 和 `catch fork` 可分别停住不同事件。

对权限错误，在独立临时目录创建普通不可执行文件，不修改真实系统程序。修复后验收要求 stdout 保真、错误只到 stderr、126/127/子退出值正确、父进程回收完成。阶段故障训练见 [案例](../debug-case/README.md)。
