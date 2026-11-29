# 增量长度帧解析与回环适配

实现`lab32 filter --chunk B`：stdin原始帧流，每次读取最多B字节（1–65540），完整帧按原始顺序重新编码到stdout。Payload范围0–65536，允许二进制数据；最多256帧，总输出最多16MiB+1024字节。输入完全为空成功0；合法完整帧成功0；非法长度或EOF截断退出2，stderr诊断。若先前已有合法帧，可保留先前输出，错误帧不能交付。

实现`lab32 serve --port P --requests R`：回环TCP单连接，启动输出flush `PORT N`，接收并回送R个合法长度帧后关闭、退出0。P为0–65535，R为1–256；非法帧或截断关闭连接并退出2。网络适配复用同一增量状态机，不能要求recv一次读完Header或Payload。返回帧与输入合法帧逐字节相等。

接口见include/lab.h。调用者拥有输入与输出缓存，解析器不保留借用输入指针，最多保留一个65536字节Payload；长度计算检查SIZE_MAX溢出。Header未满时不得解读整型；禁止未对齐uint32_t指针强转，可memcpy到独立整型再ntohl。每次输入可产出0或多帧，必须推进已消费偏移。

测试固定预期与独立struct.pack('!I',len(payload))生成正确字节，不从学生输出来推导答案。分片测试--chunk1可确定性拆开每个Header/Body；合并测试一次输入多帧，网络测试分别发送Header片段和合并后续帧。完成后另检查缓冲区上限及协议错误时的清理。

## 解析器生命周期

调用者用lab32_parser_create获得已初始化的自有opaque对象，成功后负责lab32_parser_destroy，不能自行sizeof不完整类型或传未初始化内存。lab32_parser_init用于重置已经创建的对象：丢弃未完整输入及错误状态，不交付部分帧；可以用于重复测试独立流。create或init失败时不得继续feed/读取输出。

emit接收的payload只在回调期间借用，需要长期保留必须复制，不能free该指针。空Payload合法，回调不能在length=0时无条件解引用。回调返回失败会传播错误，后续必须reset后才能重新使用解析器。单个parser不允许并发操作或从emit重入feed/init/destroy；独立parser对象各有自己的状态。src/parser.c仅为明确ENOSYS骨架，未实现解析与资源逻辑。
