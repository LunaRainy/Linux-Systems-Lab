# 实测验证记录

2026-11-29，以下是首次本地交付的实际执行结果。验证源代码提交为 `5ae8ddaf95fb2df224574a9c781f4564c0db4e74`；交付提交 `951b1ea` 整理此记录及证据。2026-12-01上传及后续修复见[GitHub验证记录](validation-github.md)。课程核心保留给学习者，仓库验证与学生验收分别记录。

## 交付审计

| 内容 | 实际数量 |
|---|---:|
| 阶段 / 独立实验 | 10 / 50 |
| 可运行C最小示例 | 50 |
| 命名实验验收方法 | 369 |
| 实验 / 阶段知识题 | 190 / 121 |
| 三级提示 / 报告模板 | 50 / 50 |
| 中央独立故障案例 | 25 |
| 阶段独立调试任务 | 10 |
| Taskd综合工程骨架 | 1 |

`make audit` 强制检查数量与逐实验最低要求；[原始计数](evidence/delivery.json)。计数不代替语义审查。人工核对了教学目的和接口合同；311道编号知识题无精确原文重复。457份Markdown及284个仓库相对链接目标检查通过（外部链接不计入本地检查）；新增本记录及证据说明在交付前另做Markdown检查。

## 环境与构建

本机为Windows上的WSL2 Ubuntu22.04.5，Linux5.15.167.4，x86-64；GCC11.4、CMake3.22.1、Python3.10.12、GDB12.1、Valgrind3.18、strace，12逻辑CPU，可见内存约7.6GiB。全部实验普通用户运行，不修改宿主权限或内核配置。NTFS构建目录出现约1秒Windows/WSL时钟偏移警告；全套另在独立`/tmp`目录重新配置构建，不能用警告替代实际验证。

- Debug、Release、ASan/UBSan、TSan四种构建全部以`LSL_WERROR=ON`完成，正常目标无C编译警告；故意缺陷目标排除在默认构建之外。
- 50个实验各自独立配置、C17和`-Werror`构建，合计100项非空基础设施CTest通过，[逐实验记录](evidence/standalone.json)。
- Debug、Release、ASan/UBSan各107/107仓库检查通过；TSan线程生命周期及适用线程示例8/8通过，[运行摘要](evidence/tests.json)、[构建摘要](evidence/builds.json)。这里的sanitizer结论仅针对已实现示例和公共基础设施。
- Python基础设施250项测试、Taskd客户端/基准辅助54项测试通过。Taskd另有49项配置/CLI测试及34项直接C配置/日志检查；这些测试不认证未实现的服务核心。

复现主要检查：

```bash
make doctor
make audit
make infrastructure
ctest --test-dir build/debug -L '^contract$' --output-on-failure --no-tests=error
cmake --preset release -DLSL_WERROR=ON
cmake --build --preset release --parallel 3
ctest --test-dir build/release -L '^infrastructure$' --output-on-failure --no-tests=error
cmake --preset asan -DLSL_WERROR=ON
cmake --build --preset asan --parallel 3
ctest --test-dir build/asan -L '^infrastructure$' --output-on-failure --no-tests=error
```

50个独立构建可使用相同单实验命令逐个复现；`--no-tests=error`不能省略：

```bash
python3 - <<'PY'
import pathlib, subprocess, tempfile
labs = sorted(pathlib.Path('labs').glob('phase*/lab-*/lab.json'))
assert len(labs) == 50
for metadata in labs:
    with tempfile.TemporaryDirectory(prefix='lsl-verify-') as build:
        subprocess.run(['cmake','-S',str(metadata.parent),'-B',build,
                        '-DCMAKE_BUILD_TYPE=Debug','-DCMAKE_C_FLAGS=-Werror'],check=True,timeout=120)
        subprocess.run(['cmake','--build',build,'--parallel','2'],check=True,timeout=120)
        subprocess.run(['ctest','--test-dir',build,'-L','^infrastructure$',
                        '--output-on-failure','--no-tests=error'],check=True,timeout=120)
PY
```

## 真实验收状态

`contract`标签的50/50检查通过：它实际执行全部学生测试，验证骨架确实被拒绝、没有少执行测试或框架异常；已改成实现的源代码必须通过正确预期。原始严格验收共51套（50实验+Taskd）全部失败，退出状态8，符合核心TODO/77状态，未skip、未改正确预期、未将失败当作学生完成。个人进度实测0/50，读状态未创建虚假progress.json。

Taskd核心事件循环、C协议解析、线程池、任务执行和生命周期保持TODO。配置/日志、协议定义、Python客户端、资源统计基准驱动及12项严格综合验收已交付。1GiB复制、100000任务、128连接/10000请求、1000异常帧、30分钟稳定性及性能目标均有相应学生验收或单独长测试入口；未实现核心时没有声称这些验收已通过。

## 故障、安全与覆盖率

25/25中央故障案例通过CMake私有诊断构建实际复现；死锁/阻塞按10秒上限终止，ASan/UBSan/TSan/Valgrind/GDB/strace证据按工具区分。监督器限时、限制RSS/线程/进程/输出，并用进程局部subreaper和PID启动时间清理自身后代，覆盖改变PGID/SID及父进程先退出。故障基线不是修复通过，[逐例观察](evidence/fault-baseline.json)、[阶段证据](validation-phase09.md)。普通测试辅助也限制合计stdout/stderr16MiB，超限和超时终止本次进程组。

Python coverage.py7.6.12：行覆盖98.41%，分支覆盖96.19%，组合覆盖97.82%；所有报告中的辅助模块分别满足行90%/分支80%。[完整报告](evidence/python-coverage.json)。C公共基础设施gcov结果：

| 文件 | 行覆盖 | 分支至少执行一次 |
|---|---:|---:|
| common/fault.c | 100.00% | 85.00% |
| capstone/src/config.c | 100.00% | 95.48% |
| capstone/src/log.c | 100.00% | 94.44% |
| capstone/src/main.c | 97.44% | 90.00% |

[C原始摘要](evidence/c-coverage.json)。Taskd客户端与基准工具各100%行/分支覆盖。正常配置/日志程序Valgrind实际6次分配/6次释放、零残留、零错误。故意泄漏等缺陷程序的检测诊断属于教学故障基线，单独隔离。

## 限制与后续验证

首次本地交付时，GitHub Actions已配置Ubuntu22.04/24.04、GCC/Clang、基础设施、真实验收合同、Markdown、ASan/UBSan、TSan和覆盖率，遵循当时要求未推送远程。2026-12-01用户明确授权上传，后续远程实测以[GitHub验证记录](validation-github.md)为准。本机没有Clang/perf，不能将本机结果当作对应环境实测。硬件计数器和抓包权限受WSL/容器限制，不自动更改宿主设置。

未生成Taskd吞吐量、P95或30分钟稳定性数据。基准入口只在结果校验成功后记录真实数据，脚本化辅助对端仅用于验证测试工具，不是Taskd实现或性能结果。学生完成核心后执行`make acceptance`、`make test-capstone`和`capstone/testing.md`中的长测试/性能矩阵，再更新自己的报告。工程源码、测试和文档由AI辅助建设，个人知识确认及学习总结由学习者完成。
