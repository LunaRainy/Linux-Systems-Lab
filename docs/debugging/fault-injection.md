# 受控故障注入

`common/fault.c` 提供带显式上下文的 read/write/open/malloc 包装。上下文属于调用者，禁止跨线程无锁共享。同一调用流中第 `at` 次操作返回指定 errno，随后恢复真实调用；error 为0时限制本次传输长度。`at=0` 或 NULL 禁用。API 保留原系统调用的返回值及所有权，不自动重试、不关闭 fd、不释放分配。

可复现 EINTR、EAGAIN、ENOMEM、EACCES、EMFILE 和短读短写。基础设施测试另用本进程 pipe 的读端关闭制造真实 EPIPE、socketpair 关闭对端制造 EOF。不会耗尽宿主资源或改变系统配置。此包装需要显式接入学生测试构建，不能声称未经接入的直接系统调用也受到注入；用 `lsl_fault` 替换依赖后再验收错误路径。

例如 `lsl_fault plan = {0, 1, EINTR, 0};` 后第一次 `lsl_read(&plan, fd, buf, len)` 失败。请学习者自行决定何时重试及怎样保持状态。不得把 EAGAIN 当作 EOF，不能对 EACCES 无限重试。实验生产构建仍可以直接使用 POSIX 接口。

`tests/support.py` 为故障进程设置独立会话、CPU/文件/fd/进程上限和超时，仅清理本次进程组。ASan 需要很大的虚拟地址保留区，因此通用限制不设置 RLIMIT_AS；故意有内存缺陷的案例另设实际分配上限。
