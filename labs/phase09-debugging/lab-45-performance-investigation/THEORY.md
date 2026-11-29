# 原理与诊断边界

性能分析先固定工作量和正确性，再选择观测工具。墙钟包含调度和等待，进程CPU时间统计执行；strace -c统计系统调用却引入追踪开销，perf依赖内核支持、权限及硬件计数器。不能为获得计数器而默认更改宿主perf_event_paranoid或请求root，WSL缺失功能须标记未测。

热点说明时间集中在哪里，不自动证明根因。频繁分配、逐字节系统调用、每元素争锁、跨行访问和忙等可能具有不同优化方向；减少调用次数与降低单次延迟是不同策略。编译器会删除无可观察效果的循环，必须使待测结果被使用；volatile只可用于某些测量约束，不能替代线程同步。

每组至少5次，保留原始值、中位数、最小/最大及环境；不要只挑最好结果。优化前后使用完全相同输入、Release配置和验证器，不以降低任务数量换取速度。功能错误、队列丢任务或计时为负的样本不能加入有效性能结论。跨机器绝对目标不作保证。

```mermaid
flowchart LR
  F[固定输入与正确性oracle] --> B[baseline至少5次]
  F --> O[optimized至少5次]
  B --> R[原始数据/中位数/波动]
  O --> R
  R --> P[CPU/调用/分配/锁/缓存证据]
  P --> H[有依据的瓶颈假设]
```

参考[Linux perf工具文档](https://www.kernel.org/doc/html/latest/tools/perf/index.html)、[GCC优化选项](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)、[strace(1)](https://man7.org/linux/man-pages/man1/strace.1.html)。查询`man 1 perf-stat`、`man 1 time`。
