# 调试任务

现象：本实验在正常小输入下可能工作，但错误路径或边界产生错误结果。先用tests/acceptance.py中的测试名定位可重复的输入，禁止只增加sleep。

```bash
make build LAB=07
strace -f -o build/lab07.strace ./build/debug/bin/lab07 --help
make valgrind LAB=07
```

--help若不在本实验任务合同中，应报告用法错误；它不是完整验收。将命令换成TASK中的真实最小复现。观察实际read/write字节数、errno及close是否匹配获得的资源。记录观察、假设、证据、根因与修复后验证，不预先假定根因。

阶段的独立故障程序见 [阶段调试任务](../DEBUGGING.md)。完成当前实验的异常输入测试，并运行阶段故障后填写自己的report.md；工具不能代替你确认理解。
