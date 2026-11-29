# 独立故障N07：同一合法字节流，输入组合改变后结果不同

程序故意存在协议逻辑缺陷，与正常示例隔离。输入最多32字节、不联网、不分配大内存、不创建子进程、超时2秒；修复由学习者独立完成。

```bash
cc -std=c17 -Wall -Wextra -g3 -O0 labs/phase07-network/debug-case/main.c -o /tmp/lsl-n07-fault
python3 - <<'PY'
import struct,subprocess
a=struct.pack('!I',1)+b'a'
b=struct.pack('!I',1)+b'b'
for data in (a,a+b):
    r=subprocess.run(['/tmp/lsl-n07-fault'],input=data,capture_output=True,timeout=2)
    print('input_hex=',data.hex(),'exit=',r.returncode,'stdout=',r.stdout,'stderr=',r.stderr)
PY
```

现象：一个合法帧能接受，而一次输入两个合法帧时报告错误。调查：字节序、长度含义、输入消费位置和一次read的边界分别提出可证伪假设。建议`strace -e read,write`及GDB观察累计长度；不直接提供最终根因或修复代码。

修复验收：同一合法流任意分片或合并都产生相同完整帧序列；长度0、最大边界、EOF截断有明确处理；内存和运行时间保持有界。报告区分现象、假设、证据、根因和修复验证。
