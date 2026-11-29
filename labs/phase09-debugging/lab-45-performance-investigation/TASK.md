# 实验合同

实现`lab45 KIND VARIANT SIZE REPEATS`，KIND=cpu/syscall/allocation/lock/cache/wait，VARIANT=baseline/optimized，SIZE=1～1000000，REPEATS=5～20。每种工作负载均处理逻辑字节序列byte[i]=i%251，输出JSON{kind,variant,size,repeats,checksum,samples_ns,median_ns,min_ns,max_ns}。checksum是独立字节和；samples_ns长度等于REPEATS、每项为实际CLOCK_MONOTONIC测得的非负整数，摘要必须由原始样本计算。禁止编造时间或用预设常数代替测量。

baseline保留对应低效机制，optimized在保持同一工作量和结果的前提下改善。syscall模式baseline逐字节read私有文件，optimized使用有界块（最多4096字节）；测试在相同SIZE/REPEATS下独立strace检查优化版read调用确实更少。allocation模式baseline逐元素分配/释放、优化可复用有界存储；lock模式保留多线程业务正确性；cache模式比较明确数据布局；wait模式使用明确同步等待替代有界忙等。不得通过少处理字节或省略回收优化。

成功0、参数错2、资源/计时/输出失败1，错误仅stderr。tests/bench.py对四种规模、每种机制及变体运行5次并导出原始JSON（至少每组5个内部样本）；不要求任何变体在每台机器都更快。报告必须包含CPU、内存、内核/编译配置、未可用工具、假设、实际证据与后续方向。空输入SIZE=0拒绝，避免无意义吞吐除零；所有任务有上限。
