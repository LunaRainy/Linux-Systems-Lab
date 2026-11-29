# 任务与可量化验收

实现 `lab49 --port 0 --workers 2 --max-connections 16 --grace-ms 500 --idle-ms 1000`，默认仅监听127.0.0.1；READY握手为`READY 127.0.0.1 PORT\n`。W=1～32,连接1～128,grace100～5000ms,idle50～60000ms。独立骨架自带接口，不要求先完成其他Lab。

采用Taskd Length语义及opcode/status表，至少实现PING(1)->PONG、ECHO(2)->原样、STATS(5)->JSON；status0成功，未知opcode1，非法Length关闭该连接。PING/STATS由loop即时处理，不计工作任务；ECHO成功入队计accepted、完成计completed，终态互斥。返回顺序与请求接收顺序一致。

STATS字段：current_connections、total_connections、accepted_tasks、completed_tasks、failed_tasks、rejected_tasks、timed_out_tasks、queue_length、bytes_received、bytes_sent、uptime_ms、workers([idle/busy/stopping/stopped])、latency_us({count,sum,min,max})。当前连接含查询者；rx计已接收全部协议字节，tx计当前STATS响应开始前已实际发送字节；stdout READY不计网络字节。统计由loop维护或用明确同步机制保护，工作线程只返回句柄和结果。

SIGTERM停止接收新连接/任务，在grace内排空可完成任务，之后按明确策略回收，join全部worker并在3秒内退出0。空闲连接关闭；异常协议/断开仅影响该连接。验收验证准确口径、异常隔离、连接复用后fd基线、空闲超时、信号退出和非法配置；最终完整Taskd的额外功能由capstone验收检查。
