# UDP Echo与有界应用重试

数据报格式为uint32网络序ID+原始Payload；Payload0–1024字节，整个数据报4–1028字节。响应原样回送。服务`lab33 serve --port P --messages N [--max-datagram B]`，回环绑定、flush `PORT N`。P0–65535、N1–128、B4–1028默认1028；N计收到的数据报总数，包括格式错误。接收截断或不足4字节时丢弃并stderr诊断TRUNCATED或INVALID，不回送。收N个后退出0。

客户端`lab33 request --port P --id ID --payload HEX --timeout-ms T --retries R`。P1–65535、ID0–4294967295、HEX为偶数位十六进制（可空）、T20–1000ms、R0–3额外重试。每次尝试相同ID和Payload，单调钟等待匹配响应；只接受127.0.0.1目标端口且ID匹配且内容长度合法的响应，忽略旧/乱序ID。成功stdout输出Payload的小写HEX及换行、退出0；预算耗尽退出3并stderr包含TIMEOUT；参数/系统调用失败退出2。

每轮超时从本次发送开始，忽略不匹配响应不能无限延长总期限。重复响应不应输出重复结果。用有界select/poll或接收超时，不以sleep忙等。进程退出前关闭Socket；代理线程由测试显式停止和join。本任务不声称UDP可靠或恰好一次执行。

测试通过独立本地代理确定性丢弃首请求、发送不匹配ID和重复响应；服务端截断在小接收上限下验证。数据报间边界必须独立，不能把两个请求拼成字节流。
