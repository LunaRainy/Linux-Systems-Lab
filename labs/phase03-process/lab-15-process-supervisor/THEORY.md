# 有限重启与生命周期监督

监督器管理的是子进程及其状态，而非把kill成功等同于已经结束。启动、运行、等待重启、停止、最终完成应显式区分；每个成功fork的PID最终都必须wait。进程退出快于状态查询是正常情况，不能据此读取已释放记录。

```mermaid
stateDiagram-v2
  [*] --> running: validated start
  running --> done: exit 0
  running --> waiting: failure and budget remains
  waiting --> running: monotonic restart deadline
  running --> stopping: stop / timeout / quit
  stopping --> stopped: wait confirms termination
  waiting --> stopped: explicit stop
  running --> done: failure and budget exhausted
```

重启额度只限制次数还不够；必须有正的最小重启间隔，避免错误程序消耗CPU和日志。deadline用CLOCK_MONOTONIC计算，不受用户校时导致的墙钟跳变影响。到期先SIGTERM，宽限期后才SIGKILL，并且只作用于本监督器启动的任务。不能靠任意sleep同时承担等待命令、子退出及定时职责。

POSIX提供fork/exec/waitpid/kill和monotonic clock；Linux实现也可用signalfd/timerfd简化事件循环，但那是后续事件驱动阶段，本实验不强制专有接口。最小示例用waitid的WNOWAIT观察已退出状态，再waitpid真正回收，解释观察和回收的区别；它未提供重启或命令解析。可改子退出值并检查观察值与最终解码相符。

进程表由主循环唯一拥有，信号处理只发通知；控制命令和退出事件可能交错，必须以真实PID和代次对应记录，防止复用后误操作。系统时间、PID、总耗时均是动态值，只验关系及范围。

资料：[waitid / waitpid(2)](https://man7.org/linux/man-pages/man2/waitpid.2.html)、[clock_gettime(2)](https://man7.org/linux/man-pages/man2/clock_gettime.2.html)、[kill(2)](https://man7.org/linux/man-pages/man2/kill.2.html)、[signal-safety(7)](https://man7.org/linux/man-pages/man7/signal-safety.7.html)。查询 `man 2 waitid`、`man 2 clock_gettime`、`man 2 kill`。
