# 从字节和内核读回定位

用`od -An -tx1`检查encode输出，独立比较合同向量；不要只做encode/decode互逆测试，因为同样的错误可能互相抵消。使用`strace -e trace=setsockopt,getsockopt,close`确认JSON来源于真实调用。

选项对比只比较相同负载；记录失败和环境限制，不能丢弃不符合预期的运行。阶段案例见[故障任务](../debug-case/README.md)。修复后编码边界、选项0/1、无效参数全部通过，重复操作FD数稳定。
