# 可重复UDP异常调查

acceptance.py中的本地proxy以确定顺序丢弃首次请求、插入错误ID、复制响应，完全不改变宿主网络配置。记录每个实际数据报ID、尝试号、单调期限与交付次数，避免把应用重试称为UDP保证。

截断问题用小的--max-datagram与较大的数据报稳定重现。用`strace -e trace=network`检查recvmsg返回及MSG_TRUNC。修复后超时有界、代理线程join、Socket关闭，全部验收通过。阶段任务见[案例](../debug-case/README.md)。

## 手工Valgrind联机验证

自动单进程入口不支持本实验的成功服务路径，因此元数据未声称支持make valgrind。完成核心后，在终端一运行有界服务：

```bash
timeout --kill-after=1s 10s valgrind --leak-check=full --errors-for-leak-kinds=definite --error-exitcode=99 ./build/debug/bin/lab33 serve --port 0 --messages 1
```

读取PORT行，终端二用本人客户端向该127.0.0.1端口发送一条UDP请求并正常结束，再检查Valgrind真实报告。超时退出不算功能通过；不得只运行--help就声称内存验证通过。也可在受控驱动中运行完整验收，仍需检查双方清理与真实错误返回。
