# 分级诊断提示

<details>
<summary>Level 1</summary>

先固定同一PID及工作应答点，分清当前fd、累计open次数和已退出但未回收的孩子。

</details>

<details>
<summary>Level 2</summary>

READY后记录/proc/PID/fd，执行一轮再等应答，复查相同PID。管道阻塞时列出所有写端拥有者，子进程退出后检查wait的实际调用。

</details>

<details>
<summary>Level 3</summary>

局部追踪：`strace -f -e trace=openat,read,close,wait4 ./program ...`。只跟踪自己启动的程序，保留返回值和错误码，不能用脚本吞掉失败。

</details>
