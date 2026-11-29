# 接口、边界与验收

实现 `lab27 [--fail-alloc N]`，从stdin按行读取动态数组命令append INT、resize COUNT、set INDEX INT、get INDEX、pop、dump。元素为int64，值范围-1000000000～1000000000，容量上限65536。初始size/capacity=0；首次扩容为4，之后倍增至能容纳目标，resize缩小不重新分配、扩展的新元素必须置0。每个有效命令输出JSON {size,capacity,data}，get额外包含value，pop输出删除后的状态。无参数空stdin成功且无输出。语法或越界错误退出2并写stderr；分配失败退出1，stderr非空并在stdout额外输出JSON {error:"ENOMEM",data:[保留的旧元素]}。fail-alloc从1计数第N次malloc/realloc模拟ENOMEM，无需真实耗尽内存，失败不得损失原缓冲区。最多100000命令、每行<=128字节，超限拒绝；所有退出路径释放数组，零长度不调用realloc(p,0)。核心使用malloc/calloc/realloc/free，不能固定分配最大数组回避扩容。

入口 `int main(int argc,char **argv)`；公共头文件给出所有权政策，核心模块接口由学习者设计。除任务另有说明，所有输出字符串按UTF-8，JSON整数不得丢失精度，所有系统调用/库分配检查返回。禁止通过system/popen、高级语言进程或现成容器库绕过C核心。自动化合同见tests/acceptance.py；Valgrind与sanitizer另行运行。

故意错误及SIGBUS等危险案例必须限时、限制内存、隔离子进程；不修改宿主ASLR、页缓存或全局内核参数。测试未完成或环境不支持需如实记录。
