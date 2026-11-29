# 任务与可量化验收

实现 `lab47 --decode FILE --chunk N`，从文件读取Taskd请求字节流，以每次最多N字节喂入增量解析器；N为1～8192。不能将整个文件一次加载，帧内存上限65536字节。该文件驱动把网络分片与协议状态分离，独立验收不要求先实现TCP服务。

帧为uint32大端Length，计Opcode+Payload总长，合法1～65536；Opcode1PING、2ECHO、3COUNT、4HASH、5STATS。PING/STATS要求空payload，其他payload允许二进制。完整合法帧立即输出一行JSON `{"opcode":2,"payload_hex":"00ff"}`。本任务只解码，不计算业务响应。

空文件合法，返回0无输出；多帧顺序输出。非法长度返回2且stderr含BAD_LENGTH，未知opcode含BAD_OPCODE，PING/STATS非法参数含BAD_ARGUMENT。文件结束时头或body不完整返回2并含TRUNCATED；错误后不继续解码，之前完整帧可以保留。输入打开失败非零且有诊断。禁止将Taskd Length误解为只计payload。

验收覆盖分片二进制、多帧、最大body、空输入、非法长度、半个头、半个body、未知opcode和非法命令参数。与capstone/protocol.md保持编码一致，同连接响应顺序在服务集成时另行验证。
