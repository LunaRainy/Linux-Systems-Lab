# 可验收任务

实现 `lab09 MODE PATH BUFFER`，MODE=sys/stdio/pread，BUFFER为1～1048576。顺序读取整个文件，sys用read，stdio用fread，pread用显式偏移pread。输出一行JSON {bytes,checksum,calls,wall_ns,cpu_ns,rss_kib}。checksum为每个无符号字节求和模2^64；calls统计实际数据读取API调用次数，包含最终EOF调用，stdio统计fread调用而不是内核read次数。计时使用CLOCK_MONOTONIC与CLOCK_PROCESS_CPUTIME_ID，rss_kib来自getrusage且标注Linux单位。成功0、语法2、I/O1。不得根据计时断言哪种API总是更快。测试值来自独立输入。`tests/bench.py --binary PATH` 运行4种缓冲区、每模式每组5次，记录中位数、CPU、RSS、环境；内核系统调用次数须另用strace -c采集并区分stdio API次数。随机pread及缓存效应作为必须填写的扩展测量，不自动清空宿主页缓存。

接口入口为 `int main(int argc, char **argv)`，项目头文件给出退出和所有权合同；学习者自行拆分核心函数。所有关键系统调用检查返回值，长度计算与动态分配检查溢出。允许标准库做参数转换/JSON格式化，不能用库封装绕过本实验的核心机制。

测试边界见 `tests/acceptance.py`；未适用的并发及网络测试不计入本实验要求。资源泄漏必须通过进程内重复操作及Valgrind/strace补充检查，多次启动进程不能证明单进程无fd泄漏。

## 公共模块接口

头文件给出本实验的数据类型、函数声明、返回值和所有权，src/module.c是明确ENOSYS骨架。所有函数须在成功后才读取输出；不能把初始结构体的零值当作函数已经实现。CLI仍由src/main.c编排，初始入口不调用未实现函数或读取其输出。销毁函数的骨架没有获得过资源，不应被当作可用清理实现；学习者实现获得资源的函数时必须同时实现对应销毁路径。
