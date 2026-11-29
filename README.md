# Linux Systems Lab — Linux 系统编程实验室

面向具备 C 语言和操作系统基础的学习者，按工具链、文件、进程、IPC、线程、内存、网络、事件循环、调试、Taskd 综合工程递进。教学语言为简体中文，主要支持 Ubuntu 22.04 / 24.04 x86-64 和 WSL2。

这是实践课程。示例和仓库工具完整实现；学生核心程序用 `TODO(LAB-XX)` 标记，初始退出77。**基础设施测试通过不表示学生实验完成。** 个人进度从真实本地数据生成，不预填完成记录。

已交付10阶段、50实验、50可运行示例、369个命名实验验收方法、25个中央故障案例及Taskd工程骨架。最终构建、独立实验检查和覆盖率的实际证据见 [验证记录](docs/validation.md)。

## 开始

```bash
make doctor
make list
make info LAB=01
make build LAB=01
./build/debug/bin/example01
make test LAB=01        # 初始骨架应失败；查看 TASK.md 后独立实现
make progress
```

原生 Windows 不支持 Linux 系统调用，请在 Ubuntu/WSL2 中操作。基础依赖是 GCC、CMake >=3.22、Make、Python >=3.10 和 Git；安装命令及可选工具见 [环境指南](docs/getting-started/README.md)。

## 命令与验证

```bash
make infrastructure              # 仓库工具、示例和元数据
make verify PHASE=01              # 本阶段基础设施验证
make acceptance                  # 所有学生实验；未完成时应失败
make asan LAB=07                 # 独立 ASan/UBSan 构建+学生验收
make tsan LAB=25                 # 独立 TSan 构建+学生验收
make valgrind LAB=07             # 普通 Debug 构建
make debug LAB=41
make debug LAB=41 CASE=f41-index   # 选择隔离故障；案例id见lab.json
make bench LAB=45
make capstone
make test-capstone                # 综合工程核心保留给学习者，应失败
make audit                       # 强制完整课程数量审计
```

`make help` 列出入口。`PRESET=release` 选择优化构建。CMake 是唯一构建系统；实验也能独立配置：

```bash
cmake -S labs/phase01-toolchain/lab-01-command-line -B build/standalone01 -DCMAKE_BUILD_TYPE=Debug
cmake --build build/standalone01
ctest --test-dir build/standalone01 -L infrastructure --output-on-failure --no-tests=error
```

具体目录名以 `make list` 与 `lab.json` 为准。直接运行不带标签的 `ctest` 会同时执行基础设施及学生验收，初始失败是预期，但应读取具体诊断区分真实缺陷。CI 使用独立标签验证仓库，不把学生测试强制转成成功。

需要配置文件或输入路径的任务，按 TASK.md 的完整参数直接执行 `./build/debug/bin/labXX ...`。`make run LAB=XX` 使用程序的无参数入口。

CI 还执行 `ctest --test-dir build/debug -L '^contract$' --output-on-failure --no-tests=error`：实际运行每个实验的验收，初始骨架必须被拒绝，且测试框架不能导入失败或少执行声明的测试；源码已改为实现时则必须严格通过。这个标签报告的是“验收合同有效”，不把未实现代码标为实验通过，也不写学习进度。

调试阶段的 `make debug` 默认通过受限监督器复现所选故障，GDB采用batch回溯，检测器使用私有构建。观察到原始故障不代表完成修复；交互式GDB命令见实验DEBUGGING文档。

## 学习方式

每实验先读 README、THEORY、TASK，运行最小示例，再实现 `src`。HINTS 的三级提示按需展开。完成后运行验收、回答 REVIEW、执行调试任务并填写 report.md。工具不能替你确认已经掌握知识，也不会代写个人总结。

路线和当前建设状态见 [ROADMAP](ROADMAP.md)，实测证据及环境限制见 [验证记录](docs/validation.md)。[原始项目要求](docs/requirements.md)、[元数据规范](docs/metadata.md)、[长期协作约定](AGENTS.md) 是后续维护依据。

所有网络测试使用本机回环；故障程序单独隔离、限时运行。抓包、perf 和 core dump 在 WSL/容器中可能受内核或权限限制，不能把工具不可用当作验收通过。不修改系统权限配置来掩盖限制。

MIT License。课程内容及工具由 AI 辅助创建；未代做学生核心任务，未生成学生学习记录。
