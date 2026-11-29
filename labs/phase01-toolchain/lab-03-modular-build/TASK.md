# 实验任务与验收合同

完成四个源文件 main.c、parse.c、arithmetic.c、format.c 和三个公共头 parse.h、arithmetic.h、format.h。实现命令：

```text
lab03 add A B
lab03 sub A B
```

A/B 为 -1000000000～1000000000 的完整十进制字符串。成功 stdout 只有结果和换行、stderr 为空、退出 0。未知运算、数量不符、非法数值或超范围均退出 2 且只输出 stderr。输出失败退出 1。禁止 system/popen；禁止把所有核心代码移回 main.c。公共接口的详细返回值和所有权见 include/*.h。

`lab03_parse` 不接受空串和尾随内容；错误返回 -1/errno=EINVAL，保留输出值。`lab03_eval` 仅接受 ADD/SUB，计算成功写结果。`lab03_format` 输出带换行的十进制串和 NUL，返回不含 NUL 的字节数；容量不足返回 -1/errno=ENOSPC，不越界。不要返回指向局部栈数组的指针。

支持两套独立构建目录、增量编译、头文件依赖和独立测试目标。可用 `cmake -S labs/phase01-toolchain/lab-03-modular-build -B build/lab03 -DCMAKE_BUILD_TYPE=Debug` 独立启动。构建目标 `lab03`，CTest 验收目标为 acceptance.lab03。自动测试在临时目录实测修改 format.c 仅更新 format.o；修改 format.h 更新 main.o 和 format.o。重复不修改文件时不重编译。不得以清空构建目录伪装增量构建。

完成全部测试后，保存一次 Debug/Release 编译命令差异及实际观察报告。此项目不持有长期文件描述符，不需要线程/网络吞吐验收。
