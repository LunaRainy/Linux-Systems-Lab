# 接口、边界与验收

实现 `lab28 read PATH OFFSET LENGTH WINDOW`。按字节原样输出指定文件区间，OFFSET/LENGTH为无符号十进制，WINDOW为页大小的正整数倍，范围1页～1MiB。OFFSET可以非页对齐，底层mmap偏移必须向下对齐并包含前导差值，分段映射，最大同时映射长度不超过WINDOW+一页。LENGTH=0时成功且不创建零长映射；区间超出EOF、缺失文件或映射失败退出1，语法/整数溢出退出2，stdout不输出未验证区间。默认只读，不修改文件。另实现 `lab28 patch private|shared PATH OFFSET BYTE`，BYTE 0～255，修改单字节并输出修改后这一字节；private不改变磁盘文件，shared必须msync(MS_SYNC)，不承诺硬件断电验证。映射有独立生命周期，成功后关闭fd不影响映射；每段必须munmap。文件被外部截断可能导致SIGBUS，正常测试不竞态修改文件，危险复现单独隔离。禁止read/fread代替映射读取核心。

入口 `int main(int argc,char **argv)`；公共头文件给出所有权政策，公共模块接口见include/lab28.h；内部数据结构与核心实现由学习者完成。除任务另有说明，所有输出字符串按UTF-8，JSON整数不得丢失精度，所有系统调用/库分配检查返回。禁止通过system/popen、高级语言进程或现成容器库绕过C核心。自动化合同见tests/acceptance.py；Valgrind与sanitizer另行运行。

故意错误及SIGBUS等危险案例必须限时、限制内存、隔离子进程；不修改宿主ASLR、页缓存或全局内核参数。测试未完成或环境不支持需如实记录。

## 公共模块接口

头文件给出本实验的数据类型、函数声明、返回值和所有权，src/module.c是明确ENOSYS骨架。所有函数须在成功后才读取输出；不能把初始结构体的零值当作函数已经实现。CLI仍由src/main.c编排，初始入口不调用未实现函数或读取其输出。销毁函数的骨架没有获得过资源，不应被当作可用清理实现；学习者实现获得资源的函数时必须同时实现对应销毁路径。
