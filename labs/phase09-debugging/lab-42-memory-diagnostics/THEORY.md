# 原理与诊断边界

ASan在编译时插桩并维护影子内存，帮助发现许多越界与释放后访问。UBSan检查一部分未定义行为，例如有符号整数溢出。Valgrind Memcheck动态执行二进制并跟踪地址与值的有效性，速度与支持范围不同；不要把两者叠加在同一个ASan进程中。检测器报告的非法访问点不一定是对象过早释放或长度错误的起点。

堆对象从分配成功到free之前有效，栈对象随其作用域和线程生命周期变化。free不把其他别名清零，重复free和继续读旧指针都是错误。realloc失败时原对象通常仍由调用者拥有，不能先覆盖唯一指针。整数溢出可能发生在分配之前：需要先验证数量与元素大小的乘积，再分配并维护容量边界。

泄漏判断不等于RSS下降。分配器可能保留已释放空间；Valgrind的definitely lost、indirectly lost与still reachable不能简单混为一谈。本课要求无明确丢失内存块，必须保留原始分类及调用栈，不凭进程结束时操作系统回收内存宣称无泄漏。

故障库包含6种独立现象，正常测试中的修复命令必须在相应工具下运行。ASan/UBSan与TSan独立构建；内存探针不应通过修改宿主ASLR、禁用检测或吞掉退出码来变绿。工具未支持当前环境时记录实际错误，不能声称已检测。

```mermaid
stateDiagram-v2
  [*] --> Allocated: 分配成功
  Allocated --> ValidAccess: 范围内且生命周期有效
  ValidAccess --> Allocated
  Allocated --> Freed: 恰好一次free
  Freed --> Invalid: 继续访问/重复free
  Allocated --> Lost: 丢失最后拥有指针
```

参考[Clang ASan](https://clang.llvm.org/docs/AddressSanitizer.html)、[Clang UBSan](https://clang.llvm.org/docs/UndefinedBehaviorSanitizer.html)、[Valgrind Memcheck](https://valgrind.org/docs/manual/mc-manual.html)。查询`man 1 valgrind`、`man 3 malloc`。
