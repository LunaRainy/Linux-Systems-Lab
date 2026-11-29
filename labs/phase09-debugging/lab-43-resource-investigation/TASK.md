# 实验合同

实现`lab43 session`，逐行读取stdin的ASCII命令（每行最多128字节），stdout只输出JSON行并立即刷新。启动先输出{event:"ready",pid:实际PID}。命令：`fd N`打开/关闭/dev/null N次（N=0～1000），应答{event:"fd",iterations:N}；`reopen N`对本程序私有内容abc的临时文件重复打开、读第一字节并关闭，输出{event:"reopen",observed:"a"重复N次}（N<=1000）；`pipe-eof`创建私有管道并正确关闭写端，读到EOF，输出{event:"pipe-eof",bytes:0}；`children N`创建并回收N个退出0的子进程（N=0～100），输出{event:"children",exited:N}；`scan N`读取私有内容byte[i]=i%251的N字节（N<=1048576），输出{event:"scan",bytes:N,checksum:独立字节和}，单次数据read最多4096字节且使用批量读取；`quit`应答{event:"bye"}并退出0。

非法命令/范围退出2，stderr有诊断；资源/输出错误1。stdio可用于控制协议，核心文件/进程操作使用POSIX接口，不得调用外部程序伪造/proc状态。每条成功应答前工作资源已恢复基线；session继承的标准流和固定控制fd不作为泄漏。临时文件属于本会话，退出删除；EOF输入等价于quit但不得遗留子进程。

Python验收使用同PID外部/proc观测，不能靠学生自己打印“fd无泄漏”。strace检查scan 8192时read总数低于128，包含启动开销但明显排除逐字节读取。性能绝对时长不作保证，WSL ptrace限制需如实记录。
