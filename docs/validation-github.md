# GitHub上传与远程验证

2026-12-01，用户明确要求“及时上传至GitHub”，授权推送已完成的课程。本次将完整提交历史推送至[仓库main分支](https://github.com/LunaRainy/Linux-Systems-Lab/tree/main)，没有发布Release。GitHub将原 `xuan511/Linux-Systems-Lab` 地址重定向到当前规范地址，本地origin已同步更新。

## 首次上传

首次推送提交为 `951b1eaae9d9d7e9abf3f13e2ab8b71147ed53f6`，`git ls-remote origin refs/heads/main` 返回相同SHA，工作区干净，main跟踪origin/main。

[首次GitHub Actions运行](https://github.com/LunaRainy/Linux-Systems-Lab/actions/runs/46634420267)实际启动了Ubuntu22.04/24.04与GCC/Clang矩阵，以及Markdown、ASan/UBSan、TSan和覆盖率任务。此运行暴露了本机GCC验证未发现的问题：

- 两个Clang矩阵在 `examples/lab20.c` 报 `-Wstring-plus-int`，字符串字面量加偏移的写法在 `-Werror` 下构建失败。修复使用明确命名的数组表示发送数据，保持短写循环行为。
- 覆盖率任务中，进程回收测试在检查 `/proc/<pid>/stat` 后读取时遇到 `ProcessLookupError`。进程已退出，但文件可在读取期间消失。修复显式处理消失的进程，保留对仍存活进程的检查。

这些错误未通过忽略警告、跳过测试或降低覆盖率门槛处理。学生核心和故意缺陷案例仍保持原课程状态。

首次运行共8项任务，GCC两个系统矩阵、Markdown、ASan/UBSan及TSan共5项成功，Clang两个系统矩阵和覆盖率共3项失败。[任务状态与诊断摘要](evidence/github-ci-first.json)保留首次失败记录。

## 后续验证

修复后本机WSL实际通过：GCC C17及 `-Wall -Wextra -Wpedantic -Werror` 编译运行example20，输出 `unix stream bytes=3`；IPC相关13项测试连续6轮通过；完整Python基础设施251项通过；交付数量审计零问题；458份Markdown零lint错误；`git diff --check`通过。新回归明确验证ENOENT/ESRCH可接受，而仍运行状态与权限异常仍会失败。

提交 `f9f923a` 推送后，[第二轮完整远程矩阵](https://github.com/LunaRainy/Linux-Systems-Lab/actions/runs/46635162097)中覆盖率通过，GCC两个系统矩阵、Markdown、ASan/UBSan、TSan也通过。Clang继续编译后在 `capstone/src/config.c` 的可变参数错误信息辅助函数报 `-Wformat-nonliteral`；新增GCC/Clang条件保护的printf格式属性，使编译器识别该函数的格式参数和变参，并检查调用点，没有关闭格式警告。[第二轮任务快照](evidence/github-ci-second.json)保留真实结果。

格式属性补丁在WSL GCC11.4以C17、`-Wformat=2 -Werror`单独编译通过；全新 `/tmp` 独立CMake Debug构建Taskd及测试目标成功，配置API与配置CLI两项CTest通过（其中Python配置测试49项）。根Debug目录相同目标和两项CTest也通过。

## 完整远程验证通过

代码提交 `7d075e0f8255230c8e4005a3cb83bc2b19ee8396` 的[第三轮GitHub Actions](https://github.com/LunaRainy/Linux-Systems-Lab/actions/runs/46635603358)已实际完成，结论为success，8/8任务通过：

- Ubuntu22.04与Ubuntu24.04分别使用GCC、Clang，共4项矩阵，完成Debug严格构建、基础设施、真实验收合同、Release构建及Python基础设施测试。
- Markdown、ASan/UBSan、TSan、Python与C覆盖率，共4项独立任务。

[成功任务快照](evidence/github-ci-success.json)记录对应提交与任务ID。此记录之后的提交仅整理远程验证证据；最新运行状态见[GitHub Actions](https://github.com/LunaRainy/Linux-Systems-Lab/actions)。未完成的检查不能记为通过，辅助基础设施通过也不代表学生实验或Taskd核心已实现。
