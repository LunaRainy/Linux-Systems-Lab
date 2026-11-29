# 任务与可量化验收

实现 `lab46 --config FILE --log FILE [--override-workers N]`。这是配置、CLI、日志与错误码的集成练习；可以复用capstone中由基础设施提供的taskd_config_load/validate，不要求重复实现该解析器，但CLI优先级、事务发布和日志生命周期由学习者实现。独立构建骨架不依赖已完成Taskd。

INI采用Taskd的[server]配置：host=127.0.0.1,port=9090,workers=4,max_connections=128,queue_capacity=128,max_frame=65536,recv_limit=262144,send_limit=262144,idle_timeout_ms=60000,task_timeout_ms=5000,shutdown_grace_ms=5000。空的[server]使用默认值；拒绝未知/重复键及无效值。override-workers合法1～32并优先于文件值；验证全部成功后才打开日志并发布配置。

成功向stdout输出一行规范JSON对象，含以上11字段；日志以追加方式写入一行JSON `{"level":"INFO","event":"configured","workers":W}`，原有内容保留。日志写入或关闭失败返回3，stderr含LOG；配置/CLI错误返回2，stderr含CONFIG或ARGUMENT，不输出正常JSON且不创建日志。--help返回0并显示Usage，不需要config/log。所有其他模式未实现时仍77，不能让帮助通过替代核心完成。

最多64KiB配置文件、1MiB日志新增量、单测10秒。验收覆盖默认配置发布、override优先级、无效配置不产生副作用、日志打开失败、追加保留、help和未知参数。完成需说明配置对象、FILE/fd所有权及错误码，并填写报告。
