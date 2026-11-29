# 实验任务与验收合同

在 src/main.c 和 src/transform.c 完成 `lab02 INTEGER`。输入为十进制整数 -1000～1000，输出 `3 * INTEGER + 7` 的十进制结果及换行，成功退出 0。缺少、多余、非法或越界参数退出 2，stdout 为空、stderr 有诊断。输出失败退出 1。

接口 `int lab02_transform(int value, int *result)`：value 合法且 result 非空时写结果并返回 0；非法输入返回 -1 并设置 errno=EINVAL，不能改写 result。result 由调用者所有。实现一个文件作用域 static 辅助函数 `lab02_bias` 返回偏置，lab02_transform 调用它；不要把定义放进头文件。范围保证运算不会溢出 int（支持目标为 Linux x86-64）。

按下列命令生成并保存实际中间产物（在仓库根目录）：

```bash
mkdir -p build/stages02
gcc -std=c17 -I labs/phase01-toolchain/lab-02-compilation/include -E labs/phase01-toolchain/lab-02-compilation/src/main.c -o build/stages02/main.i
gcc -std=c17 -O0 -g3 -I labs/phase01-toolchain/lab-02-compilation/include -S labs/phase01-toolchain/lab-02-compilation/src/main.c -o build/stages02/main.s
gcc -std=c17 -O0 -g3 -I labs/phase01-toolchain/lab-02-compilation/include -c labs/phase01-toolchain/lab-02-compilation/src/main.c -o build/stages02/main.o
gcc -std=c17 -O0 -g3 -I labs/phase01-toolchain/lab-02-compilation/include -c labs/phase01-toolchain/lab-02-compilation/src/transform.c -o build/stages02/transform.o
gcc build/stages02/main.o build/stages02/transform.o -o build/stages02/program
nm build/stages02/main.o build/stages02/transform.o
objdump -dr build/stages02/main.o
readelf -h build/stages02/program
```

必须让 main.o 保留对 lab02_transform 的 U 引用；只链接 main.o 应当失败，再补 transform.o 应成功。不得用 system/popen 调用其他程序替代计算，不得把 main 和 transform 合并为单文件。验收除了运行结果，还检查真正的阶段产物及符号。线程/网络/大文件吞吐测试不适用；测试包含编译/链接失败，错误必须真实传播。
