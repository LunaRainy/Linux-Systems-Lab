# 监督器命令与事件协议

实现 `lab15`，从stdin读取以空白分词的命令，无引号/转义/环境展开。每行最多4096字节，每任务最多32参数，同时最多8任务，任务名为1–32个ASCII字母数字或下划线。支持：

- `start NAME RESTARTS DELAY_MS TIMEOUT_MS PROGRAM ARG...`：创建任务。RESTARTS为0–5次额外重启；DELAY_MS为10–5000，TIMEOUT_MS为50–10000（每次运行的期限）。不同任务可同时运行，任务名不覆盖活动记录。
- `status NAME`：输出 `STATUS NAME STATE ATTEMPTS`。STATE为running/waiting/stopped/done；ATTEMPTS计初始启动与后续每次实际fork的次数。
- `stop NAME`：取消重启并停止运行中的该任务，完成回收后输出 `STOP NAME`。
- `wait`：继续驱动事件循环直到所有任务done/stopped，输出 `IDLE`，不吞掉已经缓冲的后续命令。
- `quit`或EOF：停止所有本实验活动任务、回收，最后输出 `BYE`，正常退出0。

标准输出行均flush：每次成功启动输出 `START NAME PID ATTEMPT`；真实子退出输出 `EXIT NAME exit CODE` 或 `EXIT NAME signal SIGNO`；排定重启输出 `RESTART NAME NEXT_ATTEMPT`；额度耗尽或exit0后输出 `DONE NAME ATTEMPTS`；超时先输出 `TIMEOUT NAME`再停止，不自动重启；stop/quit取消计划中的重启。子程序stdin接/dev/null，stdout重定向到stderr，防止混入协议。错误命令只到stderr写 `ERROR`及原因，保留状态、继续读取；非致命命令错误不改变最终退出0。

正的重启间隔按上一次退出时刻计，不能立即重启。TIMEOUT是每次attempt的单调钟期限；停止宽限期100ms，到期可SIGKILL；每次wait必须处理EINTR与交错退出。禁止杀死非本次子进程，禁止全局kill、system/popen或无限创建。每个活动任务应有独立进程组以回收它的受控后代；本测试子程序不再创建后代。

接口见include/lab.h：任务表及argv拷贝由监督器拥有，释放前必须确认不存在运行中PID。测试通过READY事件和协议行同步，不依赖延长sleep降低概率。人工审查须检查fork/exec失败路径、退出表项的代次、停止后禁止重启及FD数量稳定。无性能基准要求，重点是有界时间/次数和资源回收。
