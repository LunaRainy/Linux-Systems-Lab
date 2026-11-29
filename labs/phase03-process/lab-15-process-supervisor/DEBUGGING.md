# 监督器状态与退出证据

用 `/bin/false` 作为受控失败程序，观察恰好初始启动加规定额度的次数，记录单调时间间隔。用 `/bin/sleep 30` 验证本实验配置的短deadline，不对无关进程发送信号。

`strace -ff -e trace=process,kill,clock_nanosleep,poll` 与日志应对应每次attempt；检查kill后仍执行wait，stop后不再START。性能不是本实验完成依据，不能以增加sleep隐藏重启/状态问题。阶段故障任务见 [案例](../debug-case/README.md)，修复后重测退出、超时及所有资源路径。
