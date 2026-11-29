# 调试训练

用 strace -f -e trace=read,write,close,wait4 跟踪一次空流传输，逐个解释 close 与 EOF 的关系。阶段故障见 ../debug/README.md；先记录阻塞的 fd 和仍持有的写端，再提出假设。

先写现象、假设、证据，再记录根因与修复后验证；不能以增加 sleep 作为同步修复。
