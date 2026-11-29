# 子进程状态管理器

实现 `lab13 [--repeat R] (--exit CODE | --signal SIGNO)...`。每个选项表示一个子任务，按输入顺序创建、等待并报告；整体重复 R 次，默认 1，总任务数最多 100。CODE 0–255；SIGNO 只允许 SIGTERM=15 或 SIGKILL=9（避免 core 文件及不可控停止态）。空任务、未知选项、越界值退出 2，先完整验证再 fork。

每个正常子进程输出 `EXIT CODE`，信号终止输出 `SIGNAL SIGNO`，均由父进程真实解码后写 stdout，不由子进程自己打印。最后输出两行 `REAPED N`、`REMAINING 0`；最后一项必须通过 waitpid(-1,...,WNOHANG) 的 -1/ECHILD 确认，而非固定打印。命令成功处理非零子退出及信号终止仍返回 0；创建/等待错误返回 2并到 stderr 诊断。子进程无标准输出。

`lab13 --repeat 100 --exit 0` 必须报告 100 个退出记录、100 个回收，无本实验僵尸残留。最多一个子进程同时存活。fork 成功后父路径均必须 waitpid；对 EINTR 重试，不重用未初始化 status。接口见 include/lab.h，结果由调用者存储、无隐式动态内存所有权转移。

允许 fork/wait/waitpid/_exit/raise；禁止 system/popen 和用固定数组伪造退出信息。验收含正常0、非零255、信号、混合顺序、100次资源回收、非法值及空输入；额外用 strace 检查 wait4 等 libc实际等待调用。进程退出测试不需要任意 sleep。
