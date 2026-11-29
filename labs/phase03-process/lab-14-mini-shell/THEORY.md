# 组合进程、描述符与前台任务

Shell 自身是用户态程序；命令解析和 cd 属于它的逻辑，创建进程、替换映像、描述符重定向及等待依赖 POSIX 接口。cd 必须改变 Shell 自身工作目录；仅在子进程 chdir 会在子退出后丢失效果。

```mermaid
flowchart LR
  A[一行输入] --> B[有界词法与语法检查]
  B --> C{独立内建命令?}
  C -->|是| D[Shell 状态改变]
  C -->|否| E[建立 pipes / fork children]
  E --> F[dup2 / close / execvp]
  F --> G[父关闭 pipe 副本]
  G --> H[前台 wait 或有界后台表]
```

`dup2(oldfd, target)` 使标准流指向已打开对象；操作成功后仍要关闭不再需要的原 FD。管道是字节流，EOF 由全部写端关闭决定。若父进程意外保留写端，即使命令均退出，末端读者仍可阻塞。

前台任务的中断和后台任务回收是两个独立问题。本实验为非交互批处理定义了明确 SIGINT 转发协议；完整交互式终端作业控制还涉及 session、进程组、tcsetpgrp，本任务不要求完整 POSIX Shell。处理信号时只使用异步信号安全操作，复杂回收在主循环完成；多级管道应具有统一生命周期。

最小示例仅演示 dup/close 的引用关系：复制 stdout，再通过副本写出固定短句并关闭副本。改变副本的 close 位置，解释 stdout 是否仍可用；不可将该示例当成完整重定向或管道实现。

资料：[dup(2)](https://man7.org/linux/man-pages/man2/dup.2.html)、[pipe(2)](https://man7.org/linux/man-pages/man2/pipe.2.html)、[setpgid(2)](https://man7.org/linux/man-pages/man2/setpgid.2.html)、[signal-safety(7)](https://man7.org/linux/man-pages/man7/signal-safety.7.html)。查询 `man 2 dup2`、`man 2 pipe`、`man 2 setpgid`。语法子集属于本实验合同，不能说等价于 POSIX Shell。
