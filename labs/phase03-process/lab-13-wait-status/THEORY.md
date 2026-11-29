# 退出状态与回收是两个事件

进程退出后，内核仍需为父进程保留最小退出信息；父进程成功等待后才释放这部分信息。在 Linux 上，退出但未回收的子进程可显示为僵尸。它不能继续执行，却仍占用进程标识等资源。父进程结束后的重新归属行为受 init/subreaper 环境影响，不能作为实验主动回收的替代。

```mermaid
stateDiagram-v2
  [*] --> running
  running --> waitable: _exit / fatal signal
  waitable --> reaped: waitpid succeeds
  running --> running: waitpid(WNOHANG) returns 0
  reaped --> [*]
```

`waitpid(pid, &status, 0)` 成功返回被等待 PID；-1 要检查 errno；WNOHANG 的 0 表示当前没有可回收状态。status 是编码状态，不是直接的退出码。只有 WIFEXITED 为真才能读取 WEXITSTATUS；只有 WIFSIGNALED 为真才能读取 WTERMSIG。不要把进程被 SIGTERM 终止解释为正常退出 15。

POSIX 规定了这些等待接口；Linux man-pages 同时说明 Linux 专有选项。普通退出值只有低 8 位可由 WEXITSTATUS 获得，本任务仅允许 0–255。不要无条件依赖 WCOREDUMP 的历史可移植性。本实验用 SIGTERM 等非 core 信号，避免输出无用大文件。

最小示例子进程 `_exit(7)`，父进程 EINTR 重试 waitpid 后打印真实解码值。可以改为 `_exit(255)` 对照；如果改成 raise(SIGTERM)，须先改解码分支，不能继续无条件 WEXITSTATUS。综合任务还需多次创建、顺序报告和确认 ECHILD。

资料：[wait(2)](https://man7.org/linux/man-pages/man2/waitpid.2.html)、[_exit(2)](https://man7.org/linux/man-pages/man2/_exit.2.html)、[signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html)。查询 `man 2 waitpid`、`man 2 _exit`、`man 7 signal`。
