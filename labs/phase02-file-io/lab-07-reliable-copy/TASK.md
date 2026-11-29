# 可验收任务

实现 `lab07 [--buffer N] [--force] SOURCE DESTINATION`。默认缓冲区16384，合法范围1～1048576。按块复制任意二进制与空文件，不缓存完整文件；支持至少1GiB。默认目标存在时失败且内容不变，只有显式--force才允许覆盖；源与目标同一(dev,ino)，包括硬链接和符号链接别名，必须在截断前拒绝。成功0，语法错2，I/O或目标冲突1；错误stderr。只允许open/read/write/close/fstat/stat相关系统接口，禁止system、popen和库级文件复制。每个获得的fd恰好释放一次，EINTR/短读写策略沿用Lab06；失败不得破坏未经授权的目标。Release复制1GiB峰值RSS<=64MiB。大文件验收独立long分类，不默认生成1GiB输出。

接口入口为 `int main(int argc, char **argv)`，项目头文件给出退出和所有权合同；学习者自行拆分核心函数。所有关键系统调用检查返回值，长度计算与动态分配检查溢出。允许标准库做参数转换/JSON格式化，不能用库封装绕过本实验的核心机制。

测试边界见 `tests/acceptance.py`；未适用的并发及网络测试不计入本实验要求。资源泄漏必须通过进程内重复操作及Valgrind/strace补充检查，多次启动进程不能证明单进程无fd泄漏。
