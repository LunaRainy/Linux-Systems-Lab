# 实验任务与验收合同

在 lib/scale.c 中实现 `int lab04_scale(int input, int *output)`，输出 input 的两倍。输入范围 -1000000～1000000，output 不得为空；错误返回 -1/errno=EINVAL，不改变 output。调用者持有输出指针，库不保存它、不分配长期资源。

在 src/main.c 中完成 `lab04 INTEGER` 的解析及输出，成功退出 0、stdout 只有结果加换行；错误参数退出 2、stdout 为空、stderr 有诊断；输出失败退出 1。构建系统将同一消费者分别链接到 lab04_math_static 和 lab04_math_shared，生成 bin/lab04 及 bin/lab04_shared，库输出到 lib/。静态/动态两个消费者必须得到同一算术结果。

必须保留 .a/.so 两个目标，不得把 scale.c 加回消费者源文件，不允许 system/popen 替代实现。共享库必须导出 lab04_scale，消费者的动态节中有 liblab04_math.so 的 NEEDED 条目，静态业务库消费者中没有该条目。不允许添加指向个人绝对路径的运行时搜索路径。执行：

```bash
cmake --build build/debug --target lab04 lab04_shared
nm build/debug/lib/liblab04_math.a
nm -D build/debug/lib/liblab04_math.so
readelf -d build/debug/bin/lab04_shared
build/debug/bin/lab04 21
build/debug/bin/lab04_shared 21
```

自动验收还把共享消费者复制到隔离目录，使库缺失；它必须由加载器报告失败，不能假装启动成功。此失败不是学生 main 的退出码 2，因为 main 尚未执行。最小示例另演示 dlopen/dlsym/dlclose，不提供目标库答案。线程竞态和网络吞吐不适用。
