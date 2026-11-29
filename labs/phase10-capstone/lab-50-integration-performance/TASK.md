# 任务与可量化验收

完成完整Taskd后执行capstone提供的功能、并发、异常协议、资源、30分钟稳定性、ASan/UBSan、TSan、Valgrind和Release性能工具，保留真实环境和原始数据。没有运行的项目写未测；性能参考目标是分析指导，不是跨机器保证。

本实验可独立编译验收的核心是C统计工具：`lab50 --samples FILE --requests N --failures F --elapsed-ms E [--require-targets]`。FILE每行一个成功请求的非负有限延迟(毫秒)，空行忽略；N为1～1000000,F为0～N,E必须为正有限数，样本数必须恰好N-F。输入只读，不修改原始文件。

输出JSON字段requests、failures、successes、failure_rate、throughput_rps、latency_ms({mean,p50,p95,p99,max})、targets_met。吞吐以成功数/(E/1000)计算，失败率F/N。百分位采用nearest-rank，即排序后ceil(p*n)的第1起始项。没有成功样本时五项延迟均null，吞吐0。targets_met要求失败0、吞吐≥5000、P95≤20；该字段表示参考目标，不把未达到伪装成成功数据。

正常有效报告返回0，即使目标未达到；只有显式--require-targets时未达到返回1且仍输出真实报告。输入/范围/数量错误返回2，stderr解释且stdout无正常JSON。全部样本最多16MiB，单测10秒。验收的固定合成样本仅验证数学，不是项目性能结果。个人性能报告必须包含CPU、RSS、fd、编译器、硬件、优化前后同输入至少5次重复和中位数/波动；分析器不替学习者编写总结。
