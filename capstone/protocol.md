# Taskd二进制协议与统计口径

请求：`Length:uint32 big-endian | Opcode:uint8 | Payload:Length-1 bytes`。
响应：`Length:uint32 big-endian | Status:uint8 | Payload:Length-1 bytes`。
Length包含Opcode/Status，范围1–65536；最大Payload65535字节。部署配置max_frame可进一步限制帧体上限。Lab32的Length只计Payload且可为0，不能复用其边界常量不作调整。不得把一次recv当作一帧。

| Opcode | 值 | 请求Payload | OK响应Payload |
|---|---:|---|---|
| PING | 1 | 必须空 | ASCII PONG |
| ECHO | 2 | 任意字节，包括空和NUL | 原样字节 |
| COUNT | 3 | 任意字节 | 字节数的ASCII十进制，无前导零、无换行；空为0 |
| HASH | 4 | 任意字节 | FNV-1a 64位结果，16个小写十六进制ASCII字符 |
| STATS | 5 | 必须空 | UTF-8 JSON对象，无尾随文本 |

FNV-1a初值14695981039346656037，每个输入字节先异或，再乘1099511628211，按模2^64截断。空输入向量`cbf29ce484222325`，ASCII hello为`a430d84680aabd0b`。这是非密码哈希；规范参考[RFC 9923](https://www.rfc-editor.org/rfc/rfc9923.html)，本协议另规定十六进制文本编码，不直接传输主机整型布局。

| Status | 值 | 意义与连接处理 |
|---|---:|---|
| OK | 0 | 正常结果 |
| BAD_OPCODE | 1 | 未知命令；消费完整合法帧后可继续连接 |
| BAD_LENGTH | 2 | 长度0、超上限或EOF截断；返回此状态后关闭连接，不猜测重同步 |
| BUSY | 3 | 有界任务队列满；请求未被接受，可继续连接 |
| TIMEOUT | 4 | 已接受任务期限到期，晚到结果丢弃，恰好一个响应 |
| INTERNAL | 5 | 已接受任务内部失败 |
| SHUTDOWN | 6 | 服务停止接收新工作，未入队请求拒绝 |
| BAD_ARGUMENT | 7 | PING/STATS非空Payload等命令参数错误 |

错误Payload默认空，允许不超过当前帧上限的UTF-8简短诊断，客户端不能依赖错误文本判断状态。未知Status是协议错误。响应以请求接收顺序返回；即使PING/STATS在事件循环直接处理，也不能越过此前该连接的排队请求。最简单合法实现是每连接一次仅一个在途任务，缓冲余下输入有界。

## STATS JSON

要求非负整数：uptime_ms、current_connections、total_connections、queue_length、accepted_tasks、completed_tasks、failed_tasks、rejected_tasks、timed_out_tasks、bytes_received、bytes_sent；workers是长度等于工作线程数的字符串数组，值为idle/busy/stopping/stopped；latency_us为`{count,sum,min,max}`非负整数对象，无样本时全部为0。可增加字段，不能省略这些字段。

- uptime_ms从服务启动的CLOCK_MONOTONIC计算。current_connections含当前STATS连接，不含内部AF_UNIX测试控制连接；total_connections在成功accept并登记时累计。close移除登记后当前数减一。
- PING/STATS为事件循环操作，不进工作队列；ECHO/COUNT/HASH成功入队时accepted_tasks加一。queue_length仅排队未开始任务。
- completed_tasks为OK终态，failed_tasks为INTERNAL终态，timed_out_tasks为TIMEOUT终态，三者互斥且只结算一次。rejected_tasks计未入队的BUSY/SHUTDOWN。协议错误不冒充已接受工作；可另加protocol_errors。
- bytes_received计成功recv的实际字节，包括Header和无效帧；bytes_sent计实际send成功字节。当前STATS快照尚未包含其自身响应的发送字节。例如ECHO('ok')后立即STATS，若没有其他流量，快照rx=12、tx=7。
- latency_us对已接受任务的终态响应进入输出队列时记录，从成功入队到终态提交，包含排队时间。它不声称客户端已收到结果。sum用于计算均值，min/max保留真实样本，不能以未采样0污染最小值。

主循环唯一更新连接、队列统计和结算计数；工作线程仅返回拥有的数据结果及时间。worker状态采用Mutex保护快照或C11原子发布，禁止volatile冒充同步。读取STATS应得到定义清楚的一致快照，不读取正在释放的连接指针。
