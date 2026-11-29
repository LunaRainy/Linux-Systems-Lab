# 接口、边界与验收

实现 `lab27 [--fail-alloc N]`，从stdin按行读取动态数组命令append INT、resize COUNT、set INDEX INT、get INDEX、pop、dump。元素为int64，值范围-1000000000～1000000000，容量上限65536。初始size/capacity=0；首次扩容为4，之后倍增至能容纳目标，resize缩小不重新分配、扩展的新元素必须置0。每个有效命令输出JSON {size,capacity,data}，get额外包含value，pop输出删除后的状态。无参数空stdin成功且无输出。语法或越界错误退出2并写stderr；分配失败退出1，stderr非空并在stdout额外输出JSON {error:"ENOMEM",data:[保留的旧元素]}。fail-alloc从1计数第N次malloc/realloc模拟ENOMEM，无需真实耗尽内存，失败不得损失原缓冲区。最多100000命令、每行<=128字节，超限拒绝；所有退出路径释放数组，零长度不调用realloc(p,0)。核心使用malloc/calloc/realloc/free，不能固定分配最大数组回避扩容。

入口 `int main(int argc,char **argv)`；公共头文件给出所有权政策，公共模块接口见include/lab27.h；内部数据结构与核心实现由学习者完成。除任务另有说明，所有输出字符串按UTF-8，JSON整数不得丢失精度，所有系统调用/库分配检查返回。禁止通过system/popen、高级语言进程或现成容器库绕过C核心。自动化合同见tests/acceptance.py；Valgrind与sanitizer另行运行。

故意错误及SIGBUS等危险案例必须限时、限制内存、隔离子进程；不修改宿主ASLR、页缓存或全局内核参数。测试未完成或环境不支持需如实记录。

## 公共模块接口

头文件给出本实验的数据类型、函数声明、返回值和所有权，src/module.c是明确ENOSYS骨架。所有函数须在成功后才读取输出；不能把初始结构体的零值当作函数已经实现。CLI仍由src/main.c编排，初始入口不调用未实现函数或读取其输出。销毁函数的骨架没有获得过资源，不应被当作可用清理实现；学习者实现获得资源的函数时必须同时实现对应销毁路径。

动态数组使用lab27_array；动态字节缓冲使用lab27_buffer（最多1MiB、保留二进制NUL、不隐式终止字符串）。两者都需实现，字节缓冲不是用固定最大数组替代。公开字段仅用于只读观察，不能由调用者绕过API修改。调用者先以{0}初始化容器/分配计划，init成功后才能使用；计划是借用对象，必须活到容器销毁。数组越界/空pop返回ERANGE，非法值/空指针EINVAL，容量计算溢出EOVERFLOW，上限超出E2BIG，分配失败ENOMEM，均保留既有数据。buffer输入不得与其拥有的存储重叠；需要自追加时由调用者先复制到独立临时存储。字节缓冲必须另作API验证，包括空追加、二进制追加、扩容和故障注入；现有CLI数组通过不能代替该验证。
