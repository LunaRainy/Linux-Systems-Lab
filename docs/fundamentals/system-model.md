# 从 C 程序到 Linux 资源

## 接口属于哪一层

ISO C 规定语言和标准库，例如对象生命周期、整数转换以及 `fopen`/`fread`。它没有规定 Linux 进程、文件描述符和 `epoll`。POSIX 在兼容系统上规定 `read`、`fork`、`pthread_create` 等接口的可观察语义。Linux 的实现还提供 `/proc`、`epoll`、`eventfd`、`timerfd`、`signalfd`；这些不能作为所有操作系统的通则。glibc 是 Ubuntu 常用的 C 库，其封装及特性宏也不能直接等同于内核 ABI。

```mermaid
flowchart TD
    A[C17 源码] --> B[编译器与链接器]
    B --> C[ELF 文件]
    C --> D[Linux 创建进程映像]
    D --> E[用户态指令与 C 库]
    E -->|必要时进入系统调用| F[内核验证参数和访问资源]
    F -->|返回值及错误| E
```

库函数不一定进入内核：用户缓冲区内的 `fread` 可以直接复制已有数据。一个库调用也可能需要多个系统调用。系统调用失败通常返回 `-1` 并设置线程相关的 `errno`，但 pthread 接口通常直接返回错误编号，应按各自手册检查。

## 文件描述符及所有权

文件描述符是进程中的整数索引；内核中的 open file description 保存文件偏移量及文件状态标志。`dup` 或 `fork` 后的描述符可以引用同一 open file description，因此共享偏移量。重新 `open` 相同路径通常创建另一个 open file description。这些是 POSIX 概念，Linux 细节见 [open(2)](https://man7.org/linux/man-pages/man2/open.2.html)。

```text
进程 A: fd 3 ─┐
              ├─ open file description ── 文件对象
进程 B: fd 3 ─┘       offset, status flags
```

函数接口须声明谁关闭描述符。把描述符整数传给另一个模块不会自动转移所有权；重复关闭可能误关闭后来复用同一个整数的新资源。内存指针、映射、线程及子进程也应有同样清晰的获得、移交和释放规则。

## 数据传输不是一次调用的承诺

`read(fd, buf, n)` 返回实际读取的字节数；小于 `n` 仍可能成功。返回 0 的意义取决于资源和请求，普通非零读取请求通常表示 EOF；错误返回 `-1`。在 Linux/POSIX 上，EINTR 和非阻塞接口的 EAGAIN 是需要按接口状态处理的结果。不能用一次成功调用推断完整应用消息已经到达。[read(2)](https://man7.org/linux/man-pages/man2/read.2.html)

```text
应用消息 -> 一段或多段字节 -> 内核缓冲区 -> 一次或多次读取
          应用边界由协议定义；TCP 不保存写入调用的边界。
```

可靠写入须跟踪已写数量，遇到错误保留可解释的状态。输入长度参与加法、乘法或缓冲区分配时，先检查溢出和上限。处理 EINTR 不能变成无条件重试所有错误；EACCES、EBADF 等通常需要向调用者报告。

## 地址空间和并发

`/proc/self/maps` 展示 Linux 进程的虚拟映射及权限，不是物理内存布局。ASLR、链接模式和分配器会使实际地址变化；测试应验证关系和权限，不能固定某个地址值。[内核 proc 文档](https://docs.kernel.org/filesystems/proc.html)

线程共享同一进程的地址空间，调度顺序不提供数据同步保证。`volatile` 约束部分编译器行为，不能建立线程间 happens-before 关系。使用 Mutex、Condition Variable 或适合的 C 原子操作；条件变量等待须在锁内循环验证谓词。故障一次没有出现不能证明不存在数据竞争。

## 验证语义

每个报告分别记录观察、假设、证据、原因和修复后验证。进程被 SIGKILL 终止只模拟该进程的突然退出，不等同于存储硬件断电。工具报告仅涵盖实际执行路径；`perf` 的硬件事件结果依赖 CPU、内核和权限。

进一步阅读及标准入口见 [参考资料](../references/README.md)。本章的简图用于解释对象关系，并不声称表示特定版本内核结构体的精确布局。
