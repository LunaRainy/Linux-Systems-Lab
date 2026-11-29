# 接口、边界与验收

实现 `lab30 access sequential|random|stride ELEMENTS REPEATS`，ELEMENTS为1024～1048576的2次幂，REPEATS为1～1000。uint64数组按i%256初始化，每轮每元素访问恰好一次；random使用固定seed=2026的确定性置换（记录具体PRNG算法），stride使用奇数步长17模ELEMENTS，确保全覆盖。输出JSON {checksum,operations,wall_ns,cpu_ns}，checksum为所有被读值累加模2^64，operations=elements*repeats；最后输出校验防止编译器消去操作，但不能用volatile充当线程同步。另实现 `lab30 counters packed|padded THREADS ITERATIONS`，THREADS1～8，ITERATIONS1～1000000；各线程更新自己的C11原子计数器，packed相邻、padded每个槽至少64字节。join后输出同样字段，checksum和operations均为线程数*迭代数。不得断言64字节适用于所有CPU缓存行；只是本实验布局假设。成功0、用法2、系统失败1。Release测四种数据规模，每组重复5次，墙钟/CPU、CPU型号、编译选项与可用perf事件写报告，权限不足记未测，禁止修改宿主配置。

入口 `int main(int argc,char **argv)`；公共头文件给出所有权政策，公共模块接口见include/lab30.h；内部数据结构与核心实现由学习者完成。除任务另有说明，所有输出字符串按UTF-8，JSON整数不得丢失精度，所有系统调用/库分配检查返回。禁止通过system/popen、高级语言进程或现成容器库绕过C核心。自动化合同见tests/acceptance.py；Valgrind与sanitizer另行运行。

故意错误及SIGBUS等危险案例必须限时、限制内存、隔离子进程；不修改宿主ASLR、页缓存或全局内核参数。测试未完成或环境不支持需如实记录。

## 公共模块接口

头文件给出本实验的数据类型、函数声明、返回值和所有权，src/module.c是明确ENOSYS骨架。所有函数须在成功后才读取输出；不能把初始结构体的零值当作函数已经实现。CLI仍由src/main.c编排，初始入口不调用未实现函数或读取其输出。销毁函数的骨架没有获得过资源，不应被当作可用清理实现；学习者实现获得资源的函数时必须同时实现对应销毁路径。
