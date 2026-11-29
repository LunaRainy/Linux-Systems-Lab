# 技术原理

ELF 的文件头说明类型、入口、程序头表及节头表的位置。Section Header 描述链接/分析使用的节，Program Header 描述运行时加载需要的段；二者不是一一对应，一个 PT_LOAD 段可包含多个节。`.text` 常存机器指令，`.rodata` 常存只读常量，`.data` 常存有初值的可写对象，`.bss` 常为 SHT_NOBITS，不占对应长度的文件内容。

加载器依据程序头建立映射和权限。PT_LOAD 的 p_filesz 表示来自文件的内容长度，p_memsz 表示进程中的长度，后者可能更大以容纳零初始化数据。入口 e_entry 是 ELF 虚拟地址语义下的入口，不应把它当作普通文件字节偏移。PIE 的 ET_DYN 文件在运行时还涉及加载基址；ASLR 使实际地址变化，不能预设某个固定地址。

Linux `/proc/self/maps` 列出进程当前的虚拟映射：地址区间、权限、偏移、设备/inode 和可能的路径。它不是物理地址表，也不等同于 ELF 节表；堆、栈和匿名映射可以没有对应 ELF 文件节。内核及动态加载器共同建立启动环境，C 的 main 并非通常的原始 ELF 入口。

解析器面对不可信长度和偏移必须先检查乘法/加法溢出，再检查读区间是否在文件内；不能把截断输入强转结构体并解引用。目标限定 Linux x86-64、ELF64、LSB，小端以外格式明确拒绝。关闭自己打开的文件并释放临时缓冲；不执行输入 ELF 文件。工程场景包括分析部署二进制、映射权限和构建配置。

```mermaid
flowchart LR
    F[磁盘 ELF 文件] --> EH[ELF Header]
    EH --> SH[Section Headers: 链接/分析]
    EH --> PH[Program Headers: PT_LOAD]
    PH --> VM[进程虚拟映射 r-x / rw-]
    VM --> MAPS[/proc/self/maps]
    AN[堆/栈/匿名映射] --> MAPS
```

查询 `man 5 elf`、`man 5 proc_pid_maps`、`man 1 readelf`、`man 1 objdump`。参考 [Linux elf(5)](https://man7.org/linux/man-pages/man5/elf.5.html) 与 [proc_pid_maps(5)](https://man7.org/linux/man-pages/man5/proc_pid_maps.5.html)。
