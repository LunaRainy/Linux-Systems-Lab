# 实验输入输出与验收合同

实现 `lab40 --port 0 --workers 4 --max-connections 128 --queue 128 --idle-ms 5000 --task-timeout-ms 5000 --grace-ms 2000 --buffer-limit 262144 --socket-buffer 4096`。默认全部如上，仅绑定127.0.0.1，READY PORT握手。workers1～32、连接1～128、queue1～128、idle50～60000ms、task-timeout10～60000ms、grace100～5000ms、buffer-limit4096～262144、socket-buffer1024～65536，全部校验。

使用Lab39的ID帧布局，长度5～65536。opcode1 ECHO由worker返回数据；2 STATS在loop即时返回UTF-8 JSON；3 WORK的payload为delay_ms:uint32(0～2000)+数据，模拟协作工作后返回数据。响应status0成功，1 BUSY(未接受)，2 TIMEOUT(已接受但超时)，3协议/命令错误。每个已接受请求恰好一个响应；正常负载100%准确。非法帧长度关闭该连接，不能结束服务。

STATS至少含running、queued、connections、accepted、completed、rejected、timed_out、recv_buffer_high_water、send_buffer_high_water。running为正在worker处理的任务，queued为等候队列长度，connections为当前连接。接收/发送上限各按buffer-limit约束；满队列返回BUSY，慢客户端可暂停读或关闭，不能阻塞其他连接。空闲超时关闭；SIGTERM在grace内完成可完成的已接受任务，之后明确超时/关闭并回收全部线程/连接。

验收：128同时连接累计10000条正确请求、队列满的确定性拒绝、超时只响应一次、慢客户端隔离、1000异常帧存活、空闲回收、重复连接fd恢复基线及优雅排空。普通测试≤90秒，不属于30分钟稳定性/性能基准；后者在Taskd完整工程单独执行、记录环境与真实数据。

公共接口见include/lab.h，所有入参数据借用；内部获得的fd、缓冲、线程归实现负责释放。成功0、受控错误非零、未实现77。完成条件还包括知识检查、调试训练和学习者报告。
