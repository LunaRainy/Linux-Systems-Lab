# 可验收任务

实现 `lab10 [--checkpoint STAGE] INPUT TARGET`，把INPUT内容可靠替换到TARGET。同一目录内mkstemp创建唯一临时文件，写完fsync文件，rename原子替换，再fsync父目录；成功0，语法2，系统错误1。支持已存在与不存在目标，失败保留原目标或明确报告替换已发生；不修改输入，不跟随目标末端符号链接（存在时替换链接本身）。临时文件权限0600。checkpoint合法值written/file-synced/renamed/dir-synced；到指定点向stderr输出 `CHECKPOINT stage
` 并阻塞在明确握手，测试可SIGKILL；该选项仅本地故障测试使用，不靠sleep定时命中。正常路径删除临时文件；异常终止可能遗留以 `.lsl-update-` 开头的文件，恢复命令 `lab10 cleanup DIRECTORY` 仅删除归属本UID的该前缀普通文件，不跟随链接。不得通过跨文件系统临时目录rename替代同目录临时写入；不承诺硬件断电持久性已验证。

接口入口为 `int main(int argc, char **argv)`，项目头文件给出退出和所有权合同；学习者自行拆分核心函数。所有关键系统调用检查返回值，长度计算与动态分配检查溢出。允许标准库做参数转换/JSON格式化，不能用库封装绕过本实验的核心机制。

测试边界见 `tests/acceptance.py`；未适用的并发及网络测试不计入本实验要求。资源泄漏必须通过进程内重复操作及Valgrind/strace补充检查，多次启动进程不能证明单进程无fd泄漏。
