# Lab 38：eventfd、timerfd 与 signalfd

目标：理解eventfd、timerfd_create、signalfd、pthread_sigmask的机制、限制及资源所有权。前置实验：19, 21, 37，知识依赖不妨碍独立构建。

```bash
make build LAB=38
./build/debug/bin/example38
make run LAB=38
make test LAB=38
```

核心在src/main.c保留TODO，后两个命令初始失败并报告77。阅读THEORY.md和TASK.md，再按需逐级展开HINTS.md。完成后回答REVIEW.md并填写report.md，不自动生成个人总结。

独立示例编译：`cc -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Wpedantic examples/lab38.c -pthread -lrt -o /tmp/lsl-example38`，运行该路径。预期输出包含`timer event observed`。示例注释说明单个机制，可修改常量预测差异；不是完整服务实现。

只在回环和独立临时目录测试，所有进程有上限和超时，资源归测试自己的进程组。Linux专有API不可视为POSIX通用规则。WSL2/容器可完成接口练习，perf/抓包权限及性能数据受环境影响。
