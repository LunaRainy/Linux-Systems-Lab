# 调试训练

用 strace -f -e trace=network,close,unlink 检查一次连接和退出。客户端将4字节头拆成1+3字节发送，观察程序是否在错误位置把短读当作EOF。对照 /proc/PID/fd 记录重复连接后的资源基线。

先写现象、假设、证据，再记录根因与修复后验证；不能以增加 sleep 作为同步修复。
