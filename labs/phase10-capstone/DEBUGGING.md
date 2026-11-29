# 阶段独立调试任务

本阶段复现终态汇总违反生命周期不变量的故障。它不需要已经实现Taskd。现象、上限、GDB观察点和修复验收见 [状态统计故障](debug/README.md)。

```bash
python3 labs/phase10-capstone/debug/reproduce.py
```

程序退出0不能证明统计正确；用独立事件轨迹核对每个已接受任务只进入一次终态。复现不代替修复验收，知识检查和个人报告仍需学习者完成。
