# 可验收任务

实现 `lab06 read PATH` 将文件字节原样写至 stdout；`lab06 slice PATH OFFSET LENGTH` 读取从 OFFSET 开始最多 LENGTH 字节。OFFSET 和 LENGTH 是十进制非负整数，必须防止转换溢出，LENGTH 上限1048576，OFFSET 不超过 INT64_MAX。成功退出0，语法错误2，系统调用错误1；错误写 stderr，不输出伪造数据。空文件和越过EOF均成功且输出空。核心仅用 open/read/write/close/lseek；不得用 stdio、mmap、system。每次read最多16KiB，返回0才是EOF；重试EINTR，短写维护偏移，其他失败释放拥有的fd。slice不改变源文件内容。支持可控错误注入构建以验证 EINTR、短写和EACCES。

接口入口为 `int main(int argc, char **argv)`，项目头文件给出退出和所有权合同；学习者自行拆分核心函数。所有关键系统调用检查返回值，长度计算与动态分配检查溢出。允许标准库做参数转换/JSON格式化，不能用库封装绕过本实验的核心机制。

测试边界见 `tests/acceptance.py`；未适用的并发及网络测试不计入本实验要求。资源泄漏必须通过进程内重复操作及Valgrind/strace补充检查，多次启动进程不能证明单进程无fd泄漏。

## 公共模块接口

头文件给出本实验的数据类型、函数声明、返回值和所有权，src/module.c是明确ENOSYS骨架。所有函数须在成功后才读取输出；不能把初始结构体的零值当作函数已经实现。CLI仍由src/main.c编排，初始入口不调用未实现函数或读取其输出。销毁函数的骨架没有获得过资源，不应被当作可用清理实现；学习者实现获得资源的函数时必须同时实现对应销毁路径。
