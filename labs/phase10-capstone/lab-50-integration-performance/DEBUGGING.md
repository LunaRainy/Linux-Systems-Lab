# 调试与证据

先写观察、复现输入及初始假设，再用实际调用栈、系统调用或状态日志证伪；记录根因与修复后验证。不得通过删除测试或增加sleep掩盖缺陷。阶段故障见../debug/README.md。

当前实验使用独立临时目录，保存原始输入和命令/退出码；完整Taskd的Sanitizer/Valgrind检查不能只运行--help或未实现入口。

## 手动Valgrind验收

先按TASK.md在临时目录创建合法输入，使用独立Debug构建，将对应完整参数传给 `valgrind --leak-check=full --errors-for-leak-kinds=definite --error-exitcode=1 ./build/debug/bin/lab50`。Lab49还需按READY端口启动本机客户端、正常请求及断开，再只向该服务PID发送SIGTERM并等待最终汇总。记录有效路径和错误路径；自动入口因缺少专用驱动明确报告不支持，不能只执行--help。
