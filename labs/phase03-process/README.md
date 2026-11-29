# Phase 03：进程管理

本阶段用 fork、exec、wait 构造可验证的进程生命周期，再组合成有界Shell和监督器。知识路线：Lab11 → Lab12 → Lab13 → Lab14/15；Lab14涉及管道，Lab15涉及信号，可先阅读后续Lab16/19的原理而不必完成实现。

运行 `make verify PHASE=03` 验证基础设施；学生完成后逐个运行 `make test LAB=11` 至15。前者通过不代表后者通过。每个实验可独立配置CMake，测试仅使用自身二进制、临时目录和本次创建进程。阶段完成还需完成 [综合问题](REVIEW.md) 和 [独立调试案例](debug-case/README.md)。
