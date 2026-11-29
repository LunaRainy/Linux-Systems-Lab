# 验证分层、故障控制与实际测量

## 基础设施与核心验收

基础设施：`ctest --test-dir build/debug -L capstone-infrastructure --output-on-failure`。它验证配置/日志、协议客户端和基准辅助；Python脚本化peer仅用于证明辅助工具能识别正确/错误响应，不是Taskd参考实现，不计作学习者服务通过。

核心：`make test-capstone`使用独立taskd_test二进制，12个严格用例必须真实启动学习者服务。初始骨架全部报告NOT_IMPLEMENTED，不能skip、改正确预期、expectedFailure或强制成功。覆盖基本命令、空/65535字节Payload、分片合帧/顺序、非法命令与参数、1000异常长度帧、提前EOF、128持久连接/10000正确请求、满队列、超时、FD稳定基线及SIGTERM排空。普通用例设置收发/运行上限并清理自己启动的服务，不对外网施压。

`taskd`与`taskd_test`分别链接普通核心与启用TASKD_ENABLE_TEST_HOOKS的核心；生产CLI拒绝--test-control。测试临时目录为本人私有0700，控制Socket仅位于此目录，不覆盖已有文件；服务仅允许同UID本地控制，Socket权限0600，退出unlink本人创建的路径。控制命令不通过公开TCP协议，不提供任意Shell或代码执行。

控制通道使用持久AF_UNIX字节流，每行ASCII命令，成功回复`OK\n`，失败回复`ERROR 原因\n`；命令最长128字节，等待条件最多5秒。事件循环应把条件注册为待完成通知，不能阻塞整个loop等待它自己处理的事件：

| 命令 | 确定性条件 |
|---|---|
| PAUSE_WORKERS | worker全部进入可唤醒barrier且无运行中任务后确认 |
| RESUME_WORKERS | 解除barrier并唤醒；过期任务仍不得再次响应 |
| WAIT_QUEUED N | 实际队列长度达到N后确认 |
| WAIT_RX N | 累计实际recv字节至少N后确认，支持确定性半Header测试 |
| WAIT_CONNECTIONS N | TCP登记连接数恰好N后确认，不含控制通道 |
| WAIT_IDLE | 队列/运行任务/待处理结果均空，worker空闲后确认 |

满队列用一个worker+容量1，先barrier，再提交并WAIT_QUEUED，再提交第二连接验证BUSY。超时同样让worker停在barrier，由loop期限产生TIMEOUT，再释放并确认没有重复响应。禁止用猜测sleep调整调度概率。

## Sanitizer、Valgrind及长测

```bash
cmake --preset asan
cmake --build --preset asan --parallel 4
ctest --test-dir build/asan -L capstone-infrastructure --output-on-failure
ctest --test-dir build/asan -L capstone-acceptance --output-on-failure
cmake --preset tsan
cmake --build --preset tsan --parallel 4
ctest --test-dir build/tsan -L capstone-acceptance --output-on-failure
# 学习者实现后，在独立Debug构建上做有界联机Valgrind：
timeout --kill-after=1s 20s valgrind --leak-check=full --show-leak-kinds=definite --errors-for-leak-kinds=definite --error-exitcode=99 ./build/debug/bin/taskd --config capstone/config.ini
```

联机Valgrind须从另一终端向确切回环端口发送请求，并向本次服务PID发SIGTERM使其正常退出；仅--help或check-config不算核心内存验证。timeout终止也不算正常服务通过。ASan/UBSan和TSan分开构建；Valgrind不套在Sanitizer构建上。WSL/容器中的TSan地址空间映射或perf权限限制应记录实际错误，不能把未运行视为通过。

30分钟验收单独启用：

```bash
cmake -S . -B build/long -DCMAKE_BUILD_TYPE=Release -DTASKD_LONG_TESTS=ON
cmake --build build/long --parallel 4
ctest --test-dir build/long -L capstone-long --output-on-failure
```

长测在READY后累计至少1800秒真实服务时间，不提供缩短后仍宣称30分钟通过的模式。功能中断即失败，结束回收服务和临时控制Socket；初始骨架会立即报告未实现，不等待30分钟。

## 性能测量

```bash
cmake --preset release
cmake --build --preset release --parallel 4
python3 benchmarks/taskd_bench.py --server build/release/bin/taskd --config capstone/config.ini --output benchmarks/results/taskd.json
```

默认1/8/32/64/128连接，每组10000条32字节ECHO，持久连接并逐条验证内容。每组新建本人服务，记录实际吞吐、均值、最近秩P50/P95/P99、最大延迟、失败率、CPU、VmHWM峰值RSS、活动FD数。CPU按/proc统计窗口CPU秒/墙钟秒×100，使用多个核可超过100%。VmHWM为进程生命周期峰值；自行提供现有--port/--server-pid时可能包含之前负载，缺少PID则资源项为null并解释来源。没有成功响应时延迟为null，错误/中止不伪造为0ms。

默认每组最多60秒，可设1–300秒；到期剩余请求计失败/abandoned，非零退出。连接/配置/READY失败会记录错误且停止，无虚构测量。客户端Python调度、独立结果校验和本机回环也可能成为瓶颈；报告这些限制。参考目标为4 worker、至少4逻辑CPU、8GiB、Release：5000 requests/s，32连接P95≤20ms，128连接RSS≤256MiB；目标用于分析，不是跨机器保证。当前仓库没有真实Taskd性能或30分钟通过记录，因为核心由学习者实现。
