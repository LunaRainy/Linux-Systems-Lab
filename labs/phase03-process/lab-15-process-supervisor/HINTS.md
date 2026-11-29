# 三级提示

<details><summary>Level 1：写出状态与所有权</summary>
给每个任务画出运行、等待重启、正在停止及终态，标明哪次attempt拥有哪个PID。收到stop时先决定哪些未来操作必须取消。</details>
<details><summary>Level 2：事件循环驱动多个等待源</summary>
解析命令并维护有界任务表；每轮回收可等待子进程，计算最近单调钟期限，等待输入或通知，再更新状态。wait命令改变等待条件，不阻止定时器和回收推进。</details>
<details><summary>Level 3：局部 API</summary>
`clock_gettime(CLOCK_MONOTONIC, &now)` 后进行防溢出的毫秒计算。`kill(child, SIGTERM)` 的成功只是信号已发送；仍需waitpid确认。WNOHANG返回0时保持运行状态，不释放argv。</details>
