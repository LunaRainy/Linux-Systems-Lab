# 同一个进程中的程序映像替换

POSIX exec 家族成功时不返回；原代码、数据、栈被新程序替换，PID 不因 exec 改变。exec 失败返回 -1 并设置 errno，失败路径仍在原程序内。`execv` 接收以 NULL 结束的 argv 数组；`execl` 接收可变参数；带 p 的形式使用 PATH 搜索。argv[0] 是惯例上的程序名，不是内核强制的真实文件路径。

```mermaid
stateDiagram-v2
  [*] --> fork_child
  fork_child --> set_cloexec
  set_cloexec --> exec_attempt
  exec_attempt --> new_image: success, same PID
  exec_attempt --> diagnostic_then__exit: errno
  new_image --> parent_wait
  diagnostic_then__exit --> parent_wait
```

普通打开 FD 通常跨 exec 保留；描述符的 FD_CLOEXEC 标志控制成功 exec 时关闭，fork 本身不会因该标志关闭 FD。这是防止配置文件、管道写端和监听 Socket 意外泄漏给新程序的关键。工作目录和环境也可能被继承；不要把 exec 理解成新建进程。

最小示例直接 `execl` 成 `/bin/echo`，只演示“不返回”。可将路径改成确定不存在的临时名称，预测 perror、返回值和随后代码是否执行。目标实验则需要父进程等待及准确转交退出状态，示例未实现这些逻辑。

当子进程准备 exec 但失败时，应在 stderr 输出可定位错误并 `_exit(126/127)`。不要对子进程错误调用父进程的清理栈或刷新继承的 stdio。父进程始终负责 waitpid，EINTR 只重试等待。工程中也常用 posix_spawn，本实验保留 fork/exec 的观察机会。

资料：[exec(3)](https://man7.org/linux/man-pages/man3/exec.3.html)、[execve(2)](https://man7.org/linux/man-pages/man2/execve.2.html)、[fcntl(2)](https://man7.org/linux/man-pages/man2/fcntl.2.html)。查询：`man 3 exec`、`man 2 execve`、`man 2 fcntl`。这些接口属 POSIX；Linux /proc 是本测试观察 FD 的 Linux 专有窗口。
