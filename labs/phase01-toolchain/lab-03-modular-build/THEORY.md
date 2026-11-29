# 技术原理

模块把职责拆开，而头文件把函数原型和类型作为接口公布。include guard 防止同一翻译单元内重复包含；它不能阻止多个 .c 中出现同一个外部定义。应把声明放头文件、实现放 .c，让编译器检查调用约定，链接器连接模块。

CMake 生成目标及依赖关系，Make/Ninja 按这些关系运行工具。正常构建的 .o 依赖对应 .c 及编译器记录的被包含头文件。改一个实现通常只重编译那个翻译单元并重新链接；改一个公共头文件可能使多个对象失效。时间戳是许多构建器的依赖判据，因此不能靠手工删除对象模拟“增量”。本实验测试复制到隔离目录后修改文件内容并对比对象时间戳，不接触学习者原文件。

Debug 与 Release 是构建配置，不是 C 的语言模式。Debug 的符号和低优化便于单步，Release 可做内联等优化；正确程序在定义域内结果一致。依赖未定义行为的代码可能只在某配置暴露缺陷，不能以“Debug 可用”作为正确性证明。

所有解析输出参数均由调用者提供，函数不保存指针。计算使用有界 int32_t 输入和 int64_t 中间结果；格式化必须先检查目标容量。内存、输出与构建目录拥有明确生命周期。工程场景是当团队模块增多后，保证一次修改只重建必要部分且测试接口不随实现变化。

```mermaid
flowchart TD
    P[parse.c + parse.h] --> PO[parse.o]
    A[arithmetic.c + arithmetic.h] --> AO[arithmetic.o]
    F[format.c + format.h] --> FO[format.o]
    M[main.c + 三个公共头] --> MO[main.o]
    PO --> EX[lab03]
    AO --> EX
    FO --> EX
    MO --> EX
```

参考 [CMake Buildsystem](https://cmake.org/cmake/help/v3.22/manual/cmake-buildsystem.7.html) 和 [GNU Make 文件依赖](https://www.gnu.org/software/make/manual/html_node/Prerequisites.html)。本课最低 CMake 3.22，不依赖新版才有的功能。查询 `man 1 cmake`、`man 1 make`。
