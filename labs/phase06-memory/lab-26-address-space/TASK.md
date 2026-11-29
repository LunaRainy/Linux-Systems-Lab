# 接口、边界与验收

实现 `lab26 describe [--anonymous BYTES]`，BYTES为1～1048576，默认4096。只检查自身进程；不读取其他进程地址空间。输出JSON {objects,maps,values,page_size}。objects包含data、bss、heap、stack、anon，值为该活对象的uintptr_t十进制地址；values至少包含data=17、bss=0、stack=23。maps是按起址升序的数组，各项{start,end,perms,offset,path}，start/end/offset为整数，perms为Linux maps四字符权限，path没有名字时为空。必须在对象活着且匿名映射尚未解除时采样maps。data/bss是静态存储对象，heap用malloc，stack用局部对象，anon用匿名mmap，全部正确释放。输出还须包含本可执行文件的可执行映射和共享库映射。禁止将虚拟地址解释为物理地址、关闭ASLR或硬编码地址。成功0、语法2、系统或分配失败1，错误stderr。

入口 `int main(int argc,char **argv)`；公共头文件给出所有权政策，核心模块接口由学习者设计。除任务另有说明，所有输出字符串按UTF-8，JSON整数不得丢失精度，所有系统调用/库分配检查返回。禁止通过system/popen、高级语言进程或现成容器库绕过C核心。自动化合同见tests/acceptance.py；Valgrind与sanitizer另行运行。

故意错误及SIGBUS等危险案例必须限时、限制内存、隔离子进程；不修改宿主ASLR、页缓存或全局内核参数。测试未完成或环境不支持需如实记录。
