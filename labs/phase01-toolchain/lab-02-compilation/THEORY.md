# 技术原理

GCC 是驱动程序：预处理展开 include 和宏，编译器把翻译单元转换为汇编，汇编器生成可重定位对象，链接器解析对象和库中的符号并生成可执行文件。`-E`、`-S`、`-c` 分别停在不同边界；.o 含有机器码，不等于已经能直接执行。

ISO C 的翻译单元由一个源文件加上它包含的内容组成。外部链接的函数可以由另一翻译单元引用，文件作用域 static 函数只在当前翻译单元内可见。在 GNU nm 的默认输出中，T 通常表示代码段中的全局符号，t 是局部代码符号，U 是尚未在该对象中定义的符号；这属于工具/目标格式的约定，不是 C 语言规范。链接器需要把引用解析到恰好适用的定义，否则产生未定义引用或重复定义诊断。

编译时 include 路径用于找声明，不负责寻找函数实现；把声明放进头文件不能替代链接对应 .o。Debug 的 -O0/-g3 帮助观察源码与符号。Release 优化可以内联、删除不可观察的函数或重排代码，因此不能要求不同优化级别有完全相同的汇编和局部符号。测试符号时固定 -O0。

编译过程发生在编译器用户进程中，它通过文件和进程接口使用内核。运行时程序通常不再读取 .c/.h；加载器映射的是链接结果。所有中间产物写入独立临时/构建目录，不能覆盖源码。工程场景包括定位“编译成功但链接失败”和检查实际构建命令。

```mermaid
flowchart LR
    C[main.c + header] -->|gcc -E| I[main.i]
    I -->|gcc -S| S[main.s]
    S -->|gcc -c| O[main.o: U lab02_transform]
    T[transform.c] --> T2[transform.o: T lab02_transform]
    O --> L[链接器]
    T2 --> L
    L --> X[可执行文件]
```

查询 `man 1 gcc`、`man 1 nm`、`man 1 objdump`、`man 1 readelf`。参考 [GCC Overall Options](https://gcc.gnu.org/onlinedocs/gcc/Overall-Options.html) 和 [GNU nm](https://sourceware.org/binutils/docs/binutils/nm.html)。
