# Stage E 实际验证记录

验证日期：2026-11-29。环境为本项目既有WSL2 Ubuntu 22.04、GCC 11.4、CMake 3.22.1、Python 3.10.12、GDB、Valgrind及strace；未修改宿主ASLR、core_pattern或权限设置。

本记录是课程建设验证，不是学习者的完成记录。学生核心、故障修复、知识检查和个人报告仍由学习者独立完成。

## 构建与验收分离

Lab41～45分别在独立build/standaloneXX目录中实际配置、构建，并各执行example和明确未实现骨架两个非空CTest：10/10通过。使用`--no-tests=error`避免把空测试集合误报成功。

34个命名严格验收测试全部实际启动，五个实验套件均以断言失败拒绝未实现核心；未出现测试框架异常。初始程序退出77、明确报告NOT_IMPLEMENTED，不将这种退出改写为成功。

## 25个故障基线

使用`python3 debugging/reproduce.py CASE_ID`依次复现[cases.json](../debugging/cases.json)全部25项；最终同一次完整运行25/25取得规定证据。每例实际通过独立CMake诊断构建，故意有缺陷的目标不进入默认all集合。

| 工具或观察方式 | 案例数 | 实际证据 |
|---|---:|---|
| GDB batch | 2 | SIGSEGV现场及最多32帧调用栈 |
| ASan/UBSan组合构建 | 7 | 明确AddressSanitizer边界或生命周期错误 |
| UBSan单独构建 | 1 | 有符号整数溢出的runtime error |
| TSan单独构建 | 1 | 明确data race报告，工具退出66 |
| Valgrind | 3 | 明确丢失、未关闭fd、分配次数摘要 |
| strace | 4 | 重复open、受控Z状态、read/write计数 |
| 受控普通运行 | 7 | 两例到达10秒超时，其余输出可核验观察结果 |

ASan和TSan诊断目标使用独立`LSL_FAULT_SANITIZER`配置，并使用非PIE链接以适配本测试环境；它们不组合在同一二进制中。没有编造原生性能、perf硬件计数器或修复后无错误结论。故障基线复现成功不能用来认定故障已修复。

## 辅助工具与资源回收

`tests/infrastructure/test_debugging.py`的25个测试全部通过。回归中实际创建了fork后另设SID并在父进程提前退出后继续运行的后代：监督器通过临时Linux subreaper接管，依据PID与启动时间核验后终止并回收，测试确认对应/proc条目消失且没有遗留接管的孩子。监督器拒绝接管已有其他子进程的调用环境，结束后恢复原subreaper属性；不对无关进程发信号。

测试还验证了输出上限、RSS采样上限、超时、PID重用防护、工具缺失、编译失败、检测器初始化失败不被误判、CMake命令选择，以及性能记录的独立checksum和原始样本摘要一致性。RSS字段是采样峰值，不作为精确进程峰值RSS或基准数据。

使用coverage.py分支覆盖模式、显式包含以下两个文件并运行该测试集，实测：

| 辅助工具 | 行覆盖率 | 分支覆盖率 |
|---|---:|---:|
| debugging/reproduce.py | 95.88% | 96.23% |
| Lab45 tests/bench.py | 96.88% | 93.75% |

Markdownlint在当时406个Markdown文件上报告0错误。此项只验证格式，技术内容仍须随实际工具/标准变更审查。

## 后续学习者工作

逐例提交现象、假设、支持/反对证据、最终根因和修复后验证；至少完成15个不同案例。实现各实验核心后重新运行严格验收与全部适用检测。Lab45的真实优化性能测量仍未进行，因为学生实现尚未完成；工具会拒绝未实现程序和错误checksum，不能填入预设基准数据。
