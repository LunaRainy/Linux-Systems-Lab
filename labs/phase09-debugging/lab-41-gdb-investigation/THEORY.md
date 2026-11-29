# 原理与诊断边界

GDB利用调试符号把机器地址关联到源码、类型和变量。断点暂停在控制流位置，条件断点只在表达式成立时停下，watchpoint观察某个值的变化；优化可能合并变量或使其不可观察，不能把“optimized out”当作变量没有存在过。Debug构建固定-O0/-g3，Release的栈与行号对应关系需另外分析。

SIGSEGV描述访问保护异常，不直接给出根因。空指针、越界、栈耗尽和错误参数都可能在相似的库函数或读写指令中表现出来。先保存bt、frame、info args、info locals和实际输入，再沿调用者追踪指针/长度的来源；寄存器和x命令用于核对当前指令与内存，而非猜测固定地址。ASLR使地址变化，应比较区间及指向关系。

Core Dump是进程停止时的内存/寄存器快照，可能含程序自身数据，故只在隔离实验和有限core大小下启用。不得修改宿主core_pattern，不访问其他用户的core。某些WSL/容器环境不生成预期core文件，可直接在GDB中复现并如实记录限制，不能虚构core已分析。内核负责异常与ptrace等机制，GDB是用户态调试器，ELF调试节不是运行时内存布局。

```mermaid
flowchart LR
  O[观察输入/信号/退出] --> B[断点或崩溃现场]
  B --> S[栈/参数/局部变量/指令]
  S --> H[竞争假设]
  H --> V[修改输入或设置观察点验证]
  V --> E[保留或否定假设]
```

参考[GDB官方手册](https://sourceware.org/gdb/current/onlinedocs/gdb.html/)、[core(5)](https://man7.org/linux/man-pages/man5/core.5.html)、[signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html)。查询`man 1 gdb`、`man 5 core`。
