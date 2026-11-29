# 原理与诊断边界

系统调用追踪展示进程向内核提出了什么请求及实际返回值，不等于源码的意图。strace -f可跟随本实验子进程；-c提供调用计数和时间汇总，追踪本身有开销，不能拿被追踪耗时直接当原生性能。lsof与/proc/PID/fd显示当前打开对象，短暂增加与持续增长含义不同。

重复启动一个泄漏程序时，进程退出会由内核关闭fd，所以不能证明单进程无泄漏。测试应在同一PID内记录基线、执行多轮工作、等待协议确认后再比较。打开同一路径多次会创建多个open file description，偏移彼此独立；误以为新open继承旧偏移会读到错误字节，也可能造成高频调用。

管道read看到EOF必须所有写端均关闭；保留一个不再使用的写端就可能让read永远等待。子进程退出后，父进程需wait/waitpid回收退出状态；“子进程已经不运行”不同于“已回收”。故障库会在可控窗口观察Z状态，随后由拥有者清理，不能在宿主遗留僵尸或后台进程。

会话验收采用READY/命令/应答握手，Python仅检查自己启动PID的/proc条目。峰值fd、当前fd、累计打开次数属于不同统计口径；不能把瞬时值当所有路径的证明。错误码与errno要在清理调用覆盖前保存，Linux close不能盲目重试。

```mermaid
sequenceDiagram
  participant T as Test owner
  participant P as Owned process
  T->>P: 启动session
  P-->>T: ready + pid
  T->>T: 记录/proc/PID/fd基线
  T->>P: fd N / children N
  P-->>T: 完成应答
  T->>T: 比较同PID资源
  T->>P: quit并等待回收
```

参考[strace手册](https://man7.org/linux/man-pages/man1/strace.1.html)、[proc_pid_fd(5)](https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html)、[wait(2)](https://man7.org/linux/man-pages/man2/wait.2.html)、[pipe(7)](https://man7.org/linux/man-pages/man7/pipe.7.html)。查询`man 1 lsof`、`man 1 ps`。
