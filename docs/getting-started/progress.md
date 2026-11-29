# 学习进度工具

使用 Python 3 标准库，数据保存在本机 `progress/progress.json`。只读命令不会创建文件。所有时间以含时区的 UTC ISO 8601 保存，便于跨机器识别；显示的阶段和推荐实验来自现有元数据和实际记录。

```bash
python3 tools/progress.py list
python3 tools/progress.py status
python3 tools/progress.py start 01
# 先使用 CMake/统一构建入口构建学生程序。
python3 tools/progress.py check 01 --binary build/debug/bin/lab01
# 以下三项由学习者完成并确认，不能让 AI 推断已掌握知识。
python3 tools/progress.py review 01 --confirm
python3 tools/progress.py debug 01 --confirm
python3 tools/progress.py report 01 --file labs/phase01-toolchain/lab-01-cli/report.md --confirm
python3 tools/progress.py complete 01
python3 tools/progress.py note 01 --text '记录我的观察与下一步验证计划'
python3 tools/progress.py export --format markdown --output progress/reports/report.md
python3 tools/progress.py export --format json --output progress/reports/report.json
```

报告命令中的路径应替换为实际实验目录。每个子命令支持 `--help`；`--root PATH` 放在子命令前，可在另一仓库副本上操作。测试默认最多 120 秒，可用 `check --timeout 600` 调整，范围为 1–3600 秒。长时间稳定性测试应使用专用验收入口，不应挤入普通测试。

## 状态及完成条件

| 状态 | 判定 |
|---|---|
| NOT_STARTED | 没有任何个人记录 |
| IN_PROGRESS | 已开始或做笔记，尚无有效测试；也用于代码变更后旧证据失效 |
| TEST_FAILED | 当前代码的验收实际失败或超时 |
| TEST_PASSED | 当前验收实际通过，等待学习者完成检查 |
| REVIEW_PENDING | 已确认部分检查，或尚未执行最终 complete |
| COMPLETED | 当前测试通过、知识检查与调试任务本人确认、报告本人确认且文件内容未变化，并显式执行 complete |

`check` 运行 `python3 -m unittest discover -s LAB/tests -p acceptance.py -v`，设置 `LSL_BINARY` 为学生程序的绝对路径。非零返回、空测试集、跳过测试、预期失败或超时均不能作为通过证据。CLI 不提供 `--passed` 等自行声明成功的入口。骨架退出 77 时，验收失败是正常的未完成状态。

工具保存源码、头文件、测试、测试数据、元数据、公共基础设施、CMake 输入及可执行程序的 SHA-256 指纹。修改这些内容后，旧测试显示“可能失效”，完成数量会相应减少；应重新构建并运行 `check`。重新验证会清除之前的本人确认，防止把旧报告和检查套到新实现上。测试期间输入或程序变化时，结果不写入。编辑报告不影响核心测试，但会使原报告确认失效。

知识前置关系用于推荐，不阻止独立启动实验。工具优先推荐前置实验已完成的最早未完成实验；若无满足项，展示最早未完成项并保留其前置列表。推荐不等于宣称已经掌握知识。

## 数据完整性与边界

写入使用独占锁、同目录临时文件、`fsync` 和原子替换。并发写入会给出错误而不覆盖其他进程；异常中断遗留 `.lock` 时，先确认没有写入进程，再手工移除锁。损坏或未知版本的 JSON 会明确报错并保留原文件，不能静默重置为零进度。

测试在独立进程组运行；Linux 超时只结束本次验收创建的组及其后代。每个测试仍须自行清理临时文件、命名 IPC 和 Socket。Windows 本地运行只用于工具检查；Linux 实验应在 WSL2 或 Linux 下执行。个人本地 JSON 不是防篡改成绩系统；手动编辑数据会破坏证据可信性，教学协作不得伪造记录。

报告确认代表学习者本人声明报告完整；工具仅检查非空、确认动作和文件指纹，不声称自动判断其知识掌握程度。Markdown/JSON 导出呈现现有状态和笔记，不替学习者生成实验结论。
