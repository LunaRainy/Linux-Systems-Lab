# 序列化与选项探针

实现`lab34 encode --u32 U --u16 V`：U0–4294967295、V0–65535，stdout恰好6字节，先uint32大端再uint16大端，退出0；不得输出文本或把超过范围整数截断。非法输入退出2，诊断stderr。

实现`lab34 options --reuseaddr R --keepalive K --nodelay N --sndbuf S --rcvbuf B`。R/K/N只能0或1，S/B1024–65536。创建IPv4 TCP Socket，逐项setsockopt后getsockopt，stdout一条JSON，键为reuseaddr/keepalive/nodelay/sndbuf/rcvbuf，值为真实内核读回整数；不连接外部地址。任何失败退出2，关闭FD，禁止直接打印请求值冒充读回值。

参数在创建资源前完整校验。布尔值转换不接受诸如2、true字符串；十进制数解析检查尾部垃圾、负号、溢出。include/lab.h声明数据缓冲与FD所有权。所有可能失败的Socket调用检查返回，成功和错误路径都close。

完成上述核心后，`make bench LAB=34`调用独立Python回环测试辅助：两组TCP_NODELAY设置、相同输入、各5次，报告实际中位数、范围与环境。辅助脚本先调用学生选项探针，未实现则失败；它测量的是Python驱动的本地往返负载，不代表C服务吞吐或公网行为。报告必须区分配置读回与性能因果，不得预设开启Nagle一定更慢。
