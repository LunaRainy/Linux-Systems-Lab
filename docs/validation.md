# 实测验证记录

仅记录实际执行结果；数量审计不能替代运行和教学审查。学生初始骨架的验收失败应单独记录。

## 环境

2026-11-29，WSL2 Ubuntu 22.04.5 x86-64，Linux 5.15.167.4；GCC 11.4，CMake 3.22.1，Python 3.10.12，GDB 12.1，Valgrind 3.18；12逻辑 CPU，约7.6 GiB RAM。原生 Windows 仅用于编辑及 Git。

## Stage A 实际结果

- `make verify PHASE=01`：14/14 CTest 基础设施检查通过（5示例、5骨架、公共故障注入、线程生命周期、Python工具、元数据）。
- Python infrastructure：129项独立测试通过；其中78项验证进度工具。tools 的 coverage.py 7.6.12 分支插桩报告总覆盖约98%，详见后续最终重测；没有将测试通过视为学生知识掌握。
- `common/fault.c` 和线程基础设施的 ASan/UBSan 初次执行通过；不是全课程 sanitizer 验证。
- 5个实验34个验收方法已交付。初始骨架仍退出77，学生验收必须失败。
- Markdownlint 0.17.2 初次基础文档检查通过；新增实验文档待重测。
- `ctest --test-dir build/debug -L acceptance --output-on-failure`：5/5实验验收失败，日志包含明确77未实现状态；未把失败转换为成功。
- 独立 TSan 构建的 `infra.threads` 实际通过（仅线程生命周期基础设施）。

## Stage B / Phase02 实际结果

- `make verify PHASE=02`：14/14通过（5示例、5骨架及4公共检查）。5实验共36个命名验收方法，另有独立1GiB长测试和性能脚本；数量以最后审计为准，尚未完成学生核心。
- 性能脚本不会在校验字节数或checksum失败后报告有效性能。未运行1GiB学生复制或记录基准数据。
- `common/fault.c` gcov实际行覆盖100%（19行），分支执行100%，分支taken至少一次85%（20分支），满足基础设施90%/80%目标。
- ASan/UBSan Phase01/02 全部24项基础设施检查通过，未见已确认错误。

## Stage B / Phase03–04 实际结果

- `make verify PHASE=03`：14/14通过；`make verify PHASE=04`：14/14通过。
- 自身进程组、进程后代回收及信号握手独立审查；测试没有请求宿主权限配置变更。
- 独立构建复查发现 CTest 在CMake函数内启用导致空测试集；已移到目录作用域，追加非空CTest注册回归。不能将此前“No tests were found”算通过。独立构建重测继续进行。

## 待执行

- Stage A: 示例、骨架、工具、独立构建、负向验收。
- Stage B–F: 每阶段验证及全部示例。
- Stage G: 50实验、300有效测试、知识题、故障库与全部独立构建审查。
- GCC/Clang、ASan/UBSan、TSan、Valgrind、覆盖率及 Markdown lint。

Clang、perf 和 Python coverage 当前不在 WSL 环境中。不能声称相关检查已经通过。Taskd 尚为学生骨架时不运行或伪造吞吐量和30分钟稳定性结论。
