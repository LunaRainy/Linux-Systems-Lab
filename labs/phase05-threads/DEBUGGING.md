# 阶段调试任务：竞争与循环等待

debug-case中的程序故意有缺陷，不属于正常示例，不自动修复。两种任务各有独立教学目的：race研究数据竞争与输出的证据边界，deadlock研究线程等待图。默认不公开修复位置。

```bash
python3 labs/phase05-threads/debug-case/reproduce.py race
python3 labs/phase05-threads/debug-case/reproduce.py race --tsan
python3 labs/phase05-threads/debug-case/reproduce.py deadlock
```

普通复现进程最多8个工作线程、运行3秒、地址空间512MiB、单文件4MiB、64个fd；仅在临时目录编译，无后台服务。TSan需要大量虚拟地址保留，因此只对该模式放开地址空间限制，仍有3秒运行界限与固定线程数。TSan初始化失败必须记为环境限制，不记为“无竞争”。普通race运行结果不保证每次错误，不能用“少于800000”作为唯一故障判据。deadlock通过barrier构造等待，不依赖sleep。

GDB训练：在独立构建目录以同样编译选项编译deadlock.c，`gdb --args ./deadlock`，启动后Ctrl+C，执行`info threads`与`thread apply all bt`，记录线程持有/等待关系。Ctrl+C控制本GDB会话；不要向其他进程发信号。完成后结束自己启动的程序。

修复验收：race在8线程×100000次更新下精确计数，正常TSan无已确认竞争；deadlock在相同握手条件下完成并join全部线程，多次运行保持业务不变量。学习者需要提交现象、至少两种初始假设、支持/反对证据、根因及修复后命令。禁止删掉线程、跳过barrier、增加sleep或改变正确期望让故障“消失”。
