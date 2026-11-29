# 帧状态调查

先用filter模式--chunk1固定重现，再迁移到TCP。记录每轮Header累计数、Body累计数、输入消费数；日志到stderr，不能污染二进制stdout。对比独立生成的十六进制帧，不以学生输出作为参考。

阶段故障见[案例](../debug-case/README.md)。修复后零长度、65536边界、半Header、半Body、多帧合并和网络分片全部通过；用ASan检查越界，不把偶然一次recv完整读到当作正确证明。
