# 原理与工程限制

mmap把文件区间映射到虚拟地址，映射偏移必须满足系统页对齐。展示任意字节区间时需分别维护页对齐基址与用户偏移，计算差值加长度时检查溢出。MAP_PRIVATE的写时复制不回写原文件，MAP_SHARED允许共享变更，msync控制提交映射脏页的请求；其语义不等于所有硬件断电场景的绝对保证。fd和映射是两个资源，close(fd)不会自动munmap。映射成功后文件被截断，访问超出新EOF的页可能SIGBUS，因此检查初始fstat仍不能消除外部并发截断风险。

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

参考：[一手接口/实现资料](https://man7.org/linux/man-pages/man2/mmap.2.html)，本地 `man 2 mmap`。资料版本可能新于本机，核验接口特性宏与版本。工程用途包括数据缓冲、文件视图和性能诊断，不把教学分配器用于生产libc替换。
