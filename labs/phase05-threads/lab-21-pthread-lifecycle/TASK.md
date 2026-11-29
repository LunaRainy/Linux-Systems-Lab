# 可验证任务与接口合同

实现 `lab21 MODE THREADS TASKS`，MODE=join/detach，THREADS=1～32，TASKS=0～100000。将编号0～TASKS-1的任务分配给这些线程，每个任务恰好执行一次。输出单行JSON：{submitted,completed,sum,threads,live_threads}，sum为所有完成编号之和，threads为成功启动的线程数，正常退出前live_threads必须为0。TASKS=0仍正常创建/结束指定数量线程，验证空工作负载的生命周期。

成功0；参数错误2，stdout为空且stderr诊断；创建、等待、同步或输出错误1。只允许pthread_create/join/detach等POSIX线程接口，禁止以进程、system/popen替代线程。join模式必须join所有成功创建的线程，detach模式必须显式等待所有任务结束，不得通过延长sleep或在主线程直接exit假装回收。用数据结构保存每个线程独立参数，说明参数/返回对象的所有权。

接口 `int lab21_run(const struct lab21_options*, struct lab21_result*)`：选项及输出指针借用，内部拥有线程参数及句柄；完成所有回收后才能返回0。错误返回-1并设置errno（pthread返回错误码时显式转换）。输出只在成功时写入；部分创建失败也必须清理。本实验不测试线程分离后的资源数量精确瞬时值，因为回收细节由运行库调度；验收以正确同步协议和程序显式完成所有访问为准。
