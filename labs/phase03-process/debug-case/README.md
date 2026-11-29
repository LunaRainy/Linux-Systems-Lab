# 独立故障案例 P03：进程已经结束，但记录还在

用途：故意存在生命周期缺陷，与正常示例隔离；不要把其行为作为推荐实现。运行普通用户、最多父子2个进程、最多2秒、输出不足1KiB，不写磁盘、不发信号给无关进程。

```bash
cc -std=c17 -Wall -Wextra -g3 -O0 labs/phase03-process/debug-case/main.c -o /tmp/lsl-p03-fault
# 保持stdin打开但无数据；程序自己的poll限制观测窗口为2秒：
python3 - <<'PY'
import subprocess
p = subprocess.Popen(['/tmp/lsl-p03-fault'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
try:
    print(p.stdout.readline().strip(), flush=True)
    subprocess.run(['ps', '-o', 'pid,ppid,stat,cmd', '--ppid', str(p.pid)], timeout=1, check=False)
    p.wait(timeout=4)
finally:
    if p.poll() is None:
        p.kill(); p.wait()
    p.stdin.close(); p.stdout.close()
PY
```

现象：打印指定子PID后，ps仍可能显示该子进程，尽管它的任务已经结束。代码中的waitid先确保观测时子进程已退出，不靠猜测调度时机；进程状态及PID必须记录实际数据。

调查：对照 `strace -f -e trace=process` 的创建、退出、等待事件；使用GDB在父进程退出前检查等待接口参数和返回值。先提出“子仍运行”“观察未释放记录”等不同假设，并说明各自需要的证据。这里不提供最终根因或修复代码。

修复验收：父进程在退出前主动回收该子进程；重复100次不留下本案例子进程；保留错误检查且运行有界。记录观察、初始假设、证据、根因和修复后的验证。不要把父退出后由宿主重新归属处理视为本程序正确回收。
