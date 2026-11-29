# 独立故障任务 F02

程序以回环的本进程 socketpair 转发固定字节。可观察到转发数量小于预期，但它仍报告成功。输入固定、无需网络服务器、每次最多1MiB，无权限变更。缺陷程序仅用于诊断，不能用作正常实验实现。

```bash
cc -std=c17 -D_POSIX_C_SOURCE=200809L -g3 -O0 -Wall -Wextra labs/phase02-file-io/debug-case/case.c -o build/f02
timeout 5s strace -o build/f02.strace ./build/f02
```

先记录返回值及传输字节数，再提出假设。使用GDB断点观察状态，用strace核对每次调用的参数及返回，禁止靠延长sleep修复。修复验收：完整转发65536个相同输入字节，收到内容逐字节一致；非阻塞资源暂不可用时不能丢失进度；所有描述符退出时释放。该程序不会自动提供答案。
