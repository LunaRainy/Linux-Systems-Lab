# 开始实验

## 选择运行环境

主要支持 Ubuntu 22.04/24.04 的 x86-64 Linux。Windows 用户在 WSL2 Ubuntu 内执行下面的命令；MinGW 生成的是 Windows 程序，不能替代 Linux 内核接口实验。虚拟机或容器可以完成多数实验，但 `/proc`、调试权限、网络命名空间及性能计数器可见性由运行环境决定。

建议将仓库存放在 Linux 文件系统中。WSL 的 `/mnt/c` 挂载可以构建本项目，但元数据操作、权限和 I/O 性能可能与 Linux 文件系统不同，性能报告须记录实际路径及挂载方式。不要为了得到更好的数值修改宿主系统配置。

Ubuntu 包名可供环境管理员参考：`build-essential`、`cmake`、`python3`、`git`、`gdb`、`valgrind`、`strace`、`clang`。安装依赖是环境准备，实验运行不需要 root。`perf` 的包和可用功能依赖内核及发行版；缺失时记录限制。

## 第一次构建

在仓库根目录运行：

```bash
make doctor
make list
make info LAB=01
make build LAB=01
cmake --build --preset debug --target example01
./build/debug/bin/example01
make infrastructure
```

`doctor` 的缺失工具提示用于修复环境，不能视为已运行相关检查。`example01` 是完整的小示例。学生程序在 `labs/phase01-toolchain/lab-01-*/src/`；`make run LAB=01` 执行学生程序并报告其退出状态。未实现的学生程序会向标准错误输出明确说明并返回 77，因此该命令初始会失败，学生验收也必须报告失败或未完成。Python 操作入口及 Make 的错误退出码可能不同于学生程序本身，诊断中保留原始状态。

```bash
make test LAB=01
make verify PHASE=01
```

`test` 检查实验核心合同，`verify` 检查该阶段仓库教学基础设施。二者的含义不同。阅读实验的 `README.md`、`THEORY.md`、`TASK.md`，根据需要逐级展开 `HINTS.md`。完成后填写 `report.md`，回答 `REVIEW.md`，再用进度工具记录证据与学习者确认。

## CMake 直接入口

Make 只分发操作，实际编译由 CMake 管理。也可以直接运行：

```bash
cmake --preset debug
cmake --build --preset debug --parallel 2
ctest --test-dir build/debug --output-on-failure -L infrastructure
cmake --preset release
cmake --build --preset release --parallel 2
```

实验支持独立配置，例如先用 `make info LAB=01` 获取准确目录，再执行 `cmake -S <实验目录> -B build/standalone-01`。不要把尖括号占位符原样传给 Shell。独立构建不要求完成前置实验；前置关系表达知识依赖。

## 检测工具的边界

```bash
make asan LAB=07
make tsan LAB=25
make valgrind LAB=07
```

以上命令检查对应学生实现，骨架未实现时不会产生实验通过记录。ASan/UBSan、TSan 和 Valgrind 使用分离的构建或执行方式。无一次报错不能证明没有缺陷；测试应触发有关路径。

WSL2/容器上的 ptrace、硬件 perf 事件、抓包、Core Dump 及 TSan 地址空间可能受限制。先使用 [故障排查](../troubleshooting/README.md) 确认失败发生在工具初始化还是被测程序内，记录真实输出，不全局关闭 ASLR、不使用 root 掩盖权限问题。
