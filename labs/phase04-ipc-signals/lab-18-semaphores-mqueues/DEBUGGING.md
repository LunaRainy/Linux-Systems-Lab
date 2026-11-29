# 调试训练

将容量设为1并分别在生产和消费发布前断点，预测对端等待在哪个调用。用 strace -f 检查 futex/mq_timedsend/mq_timedreceive；glibc 包装的底层调用名称可能与源码 API 不同，不据此误判调用了错误接口。

先写现象、假设、证据，再记录根因与修复后验证；不能以增加 sleep 作为同步修复。
