# 接口、边界与验收

另支持 `write ID BYTE`（BYTE 0～255），将该活块的全部请求字节填为BYTE，输出 `{written:ID}`；`checksum ID` 输出 `{id:ID,checksum:各无符号字节之和}`。未分配ID按非法输入处理。此接口让外部测试独立验证数据内容在相邻块操作后保持，不是相信分配器自报“无重叠”。

实现 `lab29 ARENA_BYTES`，arena为4096～1048576且16对齐；用独立区域建立首次适配分配器，不替换libc malloc。从stdin接受 `alloc ID BYTES`、`free ID`、`stats`。ID正整数且同时存活最多128个，大小1～ARENA_BYTES-32；每块头部固定占32字节、载荷起址16对齐，分割只在剩余可容纳32字节头和16字节载荷时进行，释放合并物理相邻空闲块。alloc输出JSON {id,offset,size}；offset相对arena起址，size为请求字节。空间不足输出 {error:"ENOMEM"} 但继续；非法或重复ID退出2且stderr，不能进行未定义行为。free输出 {freed:ID}；stats输出 {live_blocks,requested_bytes,arena_bytes}。结束释放整个arena。禁止为每个请求直接malloc绕过arena管理。输出offset供独立检查器验证重叠和对齐，不得仅依赖分配器自报正确。固定种子执行至少100000次操作，全部释放后可再次分配arena-32字节。

入口 `int main(int argc,char **argv)`；公共头文件给出所有权政策，核心模块接口由学习者设计。除任务另有说明，所有输出字符串按UTF-8，JSON整数不得丢失精度，所有系统调用/库分配检查返回。禁止通过system/popen、高级语言进程或现成容器库绕过C核心。自动化合同见tests/acceptance.py；Valgrind与sanitizer另行运行。

故意错误及SIGBUS等危险案例必须限时、限制内存、隔离子进程；不修改宿主ASLR、页缓存或全局内核参数。测试未完成或环境不支持需如实记录。
