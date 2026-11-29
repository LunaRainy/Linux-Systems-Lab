# 技术原理

静态库 .a 是对象文件的归档，链接器按需要取成员以解析符号；静态链接业务库不表示整个程序连 libc 也必须静态。共享库 .so 由动态加载器在运行时映射，消费者记录依赖与重定位信息。两种方案都需要一致的函数声明和 ABI，不能仅凭文件扩展名保证兼容。

链接时 `-L` 指定库的查找位置，不保证运行时也能找到库。Linux/glibc 动态加载器根据 DT_RPATH/DT_RUNPATH、LD_LIBRARY_PATH、缓存和系统目录等规则解析依赖，具体优先顺序和安全执行模式见 ld.so(8)。本实验只在构建目录中使用 `$ORIGIN/../lib` 的 RUNPATH；不修改 /etc/ld.so.conf 或执行 ldconfig。

dlopen 返回拥有引用的句柄，失败返回 NULL，并用 dlerror 取得线程相关的错误说明。dlsym 的 NULL 值本身不能完整证明查找失败，应先清除旧 dlerror，再调用，再检查新的 dlerror。dlclose 成功减少引用；关闭后不能继续使用从该对象取得的函数指针。POSIX 允许从 dlsym 结果取得函数地址，ISO C 本身不定义通用的 void* 与函数指针转换；示例用 memcpy 复制表示并限定 Linux x86-64 的同尺寸表示。

库加载可能涉及 mmap、文件访问及重定位，实际调用代码主要在用户态执行。工程选择要考虑发布、升级兼容、进程共享和排错成本，不能把一次启动耗时推广为所有系统的性能结论。

```mermaid
flowchart LR
    O[scale.o] --> A[liblab04_math.a]
    O --> SO[liblab04_math.so]
    A --> S[lab04: 业务代码纳入链接结果]
    SO --> D[lab04_shared: 运行时依赖]
    D --> LD[加载器查找 ../lib]
```

查询 `man 3 dlopen`、`man 3 dlsym`、`man 8 ld.so`、`man 1 ar`。参考 [dlopen(3)](https://man7.org/linux/man-pages/man3/dlopen.3.html)、[dlsym(3)](https://man7.org/linux/man-pages/man3/dlsym.3.html) 和 [ld.so(8)](https://man7.org/linux/man-pages/man8/ld.so.8.html)。
