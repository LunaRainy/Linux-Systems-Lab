# 实验输入输出与验收合同

实现 `lab39 --port 0 --max-connections 64`，回环监听，READY PORT握手。定义独立的EventLoop/EventHandler/Connection/Acceptor/Timer/TaskQueue接口，loop独占网络fd，固定1～4worker，结果只经有界队列+eventfd返回。每连接最多256KiB，任务队列最多128。generation不能溢出后误认旧句柄。

帧：uint32大端body长度(5～65536)，body=`request_id:uint32大端, opcode:uint8, payload`。响应body=`request_id:uint32, status:uint8, payload`。status0成功，1非法命令/格式，2过载。opcode1 ECHO直接回显；2 POST由worker返回回显；3 TIMER的payload为delay_ms:uint32(1～1000)+数据，到期返回数据；5 BARRIER在此前已提交的worker结果全部由loop处理/丢弃后返回空数据。不同请求可乱序，必须保留ID。

客户端断开后旧结果不得发给复用fd的新连接；不将Connection裸指针交给worker。SIGTERM关闭监听、停止提交、唤醒并joinworker、回收全部连接，在3秒内退出0。未知opcode返回status1并保留连接。验收检查直接/跨线程回调、定时异步顺序、关闭后代际隔离、BARRIER及错误/退出。

公共接口见include/lab.h，所有入参数据借用；内部获得的fd、缓冲、线程归实现负责释放。成功0、受控错误非零、未实现77。完成条件还包括知识检查、调试训练和学习者报告。
