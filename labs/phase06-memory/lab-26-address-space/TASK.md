# 接口、边界与验收

实现 `lab26 describe [--anonymous BYTES]`，BYTES为1～1048576，默认4096。只检查自身进程；不读取其他进程地址空间。输出JSON {objects,maps,values,page_size}。objects包含data、bss、heap、stack、anon，值为该活对象的uintptr_t十进制地址；values至少包含data=17、bss=0、stack=23。maps是按起址升序的数组，各项{start,end,perms,offset,path}，start/end/offset为整数，perms为Linux maps四字符权限，path没有名字时为空。必须在对象活着且匿名映射尚未解除时采样maps。data/bss是静态存储对象，heap用malloc，stack用局部对象，anon用匿名mmap，全部正确释放。输出还须包含本可执行文件的可执行映射和共享库映射。禁止将虚拟地址解释为物理地址、关闭ASLR或硬编码地址。成功0、语法2、系统或分配失败1，错误stderr。

入口 `int main(int argc,char **argv)`；公共头文件给出所有权政策，公共模块接口见include/lab26.h；内部数据结构与核心实现由学习者完成。除任务另有说明，所有输出字符串按UTF-8，JSON整数不得丢失精度，所有系统调用/库分配检查返回。禁止通过system/popen、高级语言进程或现成容器库绕过C核心。自动化合同见tests/acceptance.py；Valgrind与sanitizer另行运行。

故意错误及SIGBUS等危险案例必须限时、限制内存、隔离子进程；不修改宿主ASLR、页缓存或全局内核参数。测试未完成或环境不支持需如实记录。

## 公共模块接口

头文件给出本实验的数据类型、函数声明、返回值和所有权，src/module.c是明确ENOSYS骨架。所有函数须在成功后才读取输出；不能把初始结构体的零值当作函数已经实现。CLI仍由src/main.c编排，初始入口不调用未实现函数或读取其输出。销毁函数的骨架没有获得过资源，不应被当作可用清理实现；学习者实现获得资源的函数时必须同时实现对应销毁路径。
