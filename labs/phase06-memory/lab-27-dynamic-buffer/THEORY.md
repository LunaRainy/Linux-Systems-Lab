# 原理与工程限制

realloc成功后旧指针及其派生指针失效，即使数值地址没变化；失败且size非零时原对象保持有效，因此需要临时指针承接结果。长度与容量是不同不变量，扩容时检查count*sizeof(element)溢出及容量上限。malloc新字节未初始化，读取前必须显式初始化；free结束对象生命周期，将另一个别名置NULL不会修复所有悬空引用。对零大小realloc不同标准/实现存在差异，本实验用显式free和空容器状态避免歧义。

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

参考：[一手接口/实现资料](https://man7.org/linux/man-pages/man3/realloc.3p.html)，本地 `man 3 realloc`。资料版本可能新于本机，核验接口特性宏与版本。工程用途包括数据缓冲、文件视图和性能诊断，不把教学分配器用于生产libc替换。
