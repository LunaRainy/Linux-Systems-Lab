# 可验收任务

实现 `lab08 ls DIRECTORY`：输出JSON数组，按原始文件名字节序排序，不含.和..；每项{name,type,size,blocks,mode}，type为file/directory/symlink/other，size为lstat的st_size、blocks为st_blocks、mode是权限低9位的整数。路径名测试限定UTF-8，不跟随符号链接。`lab08 du PATH` 输出JSON {logical_bytes,allocated_bytes,entries}；包括根条目及每个遍历条目，logical_bytes是每条lstat.st_size之和（包括目录与链接），allocated_bytes是st_blocks*512之和；本实验硬链接按目录条目计数，明确这与某些du默认去重语义不同。遇不可访问目录必须非零退出，不能悄悄漏项。成功0、用法2、访问/分配错误1。不得调用外部ls/du/find，不改变被遍历目录。限制最大条目100000和深度128，超限报错，防止无界资源使用。

接口入口为 `int main(int argc, char **argv)`，项目头文件给出退出和所有权合同；学习者自行拆分核心函数。所有关键系统调用检查返回值，长度计算与动态分配检查溢出。允许标准库做参数转换/JSON格式化，不能用库封装绕过本实验的核心机制。

测试边界见 `tests/acceptance.py`；未适用的并发及网络测试不计入本实验要求。资源泄漏必须通过进程内重复操作及Valgrind/strace补充检查，多次启动进程不能证明单进程无fd泄漏。

资源上限的计数包含根条目，根深度为 0；允许深度 0～128，试图进入深度 129 必须退出 1。发生中途遍历错误时，本实验要求 stdout 为空而 stderr 有诊断，不得输出看似完整的部分 JSON；可先构建有界结果再输出。UTF-8 名称仍可能含引号、换行或反斜杠，输出 JSON 必须正确转义；排序按原始 UTF-8 字节比较，不依赖 locale。

## 公共模块接口

头文件给出本实验的数据类型、函数声明、返回值和所有权，src/module.c是明确ENOSYS骨架。所有函数须在成功后才读取输出；不能把初始结构体的零值当作函数已经实现。CLI仍由src/main.c编排，初始入口不调用未实现函数或读取其输出。销毁函数的骨架没有获得过资源，不应被当作可用清理实现；学习者实现获得资源的函数时必须同时实现对应销毁路径。
