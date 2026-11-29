# 阶段独立调试任务：构建成功但无法启动

debug-case/ 是故意有缺陷的教学工程，与学生代码及正常示例隔离。不要安装其中的库，不改动系统库目录。故障类别：动态加载失败；根本原因需学习者自行定位，本文不公布修复行。

复现（在仓库根目录，无需 root，临时目录最多生成数 MiB 文件，无后台进程）：

```bash
python3 labs/phase01-toolchain/debug-case/reproduce.py
```

初始现象：CMake 配置及编译/链接成功，可执行程序启动返回非零且 stderr 有共享库相关诊断，正常问候没有输出。复现器对配置/构建各限时 30 秒，运行限时 5 秒，只创建一个子进程，不设置持久环境变量，退出清理临时文件。检测到故障不代表已修复。

手工定位时，在 build/debug01-case 中配置同一工程，记录 `find build/debug01-case -type f`、`readelf -d .../bin/phase01_fault`、`nm -D .../plugins/libphase01_greeting.so` 和 `LD_DEBUG=libs .../bin/phase01_fault` 的证据。先判断问题处于编译、链接还是加载，再提出至少两种解释并设计区分它们的实验。GDB 尚未进入 main 时也要考虑加载器阶段。

修复验收：保留分开的 bin/ 与库目录；不依赖 LD_LIBRARY_PATH、不写绝对个人路径、不复制库到系统目录。原构建目录及整体复制到另一临时目录后程序均输出 `phase01 greeting` 并退出 0；readelf 及目录布局能解释为何可重定位。学习者填写现象、假设、支持/反对证据、根因和修复后命令记录。不得用 `|| true` 或修改复现器预期代替修复。
