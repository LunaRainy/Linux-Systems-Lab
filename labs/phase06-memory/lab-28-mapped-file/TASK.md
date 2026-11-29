# 接口、边界与验收

实现 `lab28 read PATH OFFSET LENGTH WINDOW`。按字节原样输出指定文件区间，OFFSET/LENGTH为无符号十进制，WINDOW为页大小的正整数倍，范围1页～1MiB。OFFSET可以非页对齐，底层mmap偏移必须向下对齐并包含前导差值，分段映射，最大同时映射长度不超过WINDOW+一页。LENGTH=0时成功且不创建零长映射；区间超出EOF、缺失文件或映射失败退出1，语法/整数溢出退出2，stdout不输出未验证区间。默认只读，不修改文件。另实现 `lab28 patch private|shared PATH OFFSET BYTE`，BYTE 0～255，修改单字节并输出修改后这一字节；private不改变磁盘文件，shared必须msync(MS_SYNC)，不承诺硬件断电验证。映射有独立生命周期，成功后关闭fd不影响映射；每段必须munmap。文件被外部截断可能导致SIGBUS，正常测试不竞态修改文件，危险复现单独隔离。禁止read/fread代替映射读取核心。

入口 `int main(int argc,char **argv)`；公共头文件给出所有权政策，核心模块接口由学习者设计。除任务另有说明，所有输出字符串按UTF-8，JSON整数不得丢失精度，所有系统调用/库分配检查返回。禁止通过system/popen、高级语言进程或现成容器库绕过C核心。自动化合同见tests/acceptance.py；Valgrind与sanitizer另行运行。

故意错误及SIGBUS等危险案例必须限时、限制内存、隔离子进程；不修改宿主ASLR、页缓存或全局内核参数。测试未完成或环境不支持需如实记录。
