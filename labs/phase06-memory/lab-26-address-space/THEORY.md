# 原理与工程限制

进程的虚拟地址空间由映射区间组成。ELF节是文件链接视图，加载段与运行时映射不是一一对应；BSS的零初始化不要求为每个零在文件内存储字节。malloc的小对象可能来自brk堆，大对象也可能使用mmap，所以不能把所有malloc对象强制标为[heap]。/proc/self/maps报告当前进程虚拟区间、访问权限及文件偏移，不提供物理地址。ASLR影响绝对地址，测试应检查包含关系与权限。采样时所有被报告对象必须仍然存活，否则地址虽打印出来却不能合法解引用。

```mermaid
stateDiagram-v2
  [*] --> Validated: 验证大小及溢出
  Validated --> Owned: 分配或映射成功
  Owned --> Observed: 活对象被访问
  Observed --> Owned: 保持不变量
  Owned --> Released: free或munmap
  Released --> [*]
```

ISO C管理对象生命周期、对齐和C11原子；POSIX定义mmap与线程等接口；`/proc`、特定映射标签及内核性能计数器属于Linux。glibc的malloc实现策略不是ISO C要求。虚拟地址不是物理地址，64字节缓存行也不是所有架构保证。

用户态分配器可能复用已有arena，不能断言每次malloc都会系统调用。mmap操作改变内核映射；后续访问可能触发缺页。资源获得者负责释放，失败不能让调用方获得悬空指针，错误发生后先保存证据再清理。

参考：[一手接口/实现资料](https://man7.org/linux/man-pages/man5/proc_pid_maps.5.html)，本地 `man 5 proc_pid_maps`。资料版本可能新于本机，核验接口特性宏与版本。工程用途包括数据缓冲、文件视图和性能诊断，不把教学分配器用于生产libc替换。
