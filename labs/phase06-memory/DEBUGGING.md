# 独立故障任务 F06

故障程序处理固定的8字节数据。正常工具可能只看到不稳定数值，内存检测工具会提供更明确的访问证据。仅在独立子进程中运行，固定小分配，不写用户文件，不改系统参数。

```bash
cc -std=c17 -g3 -O0 -Wall -Wextra -fsanitize=address,undefined labs/phase06-memory/debug-case/case.c -o build/f06
timeout 5s ./build/f06
```

预期：初始程序被Sanitizer判为错误并非零退出。先读取调用栈、对象分配与释放记录，提出假设，再用GDB验证；不得仅根据错误标题猜测修复。修复验收：仍能保存并输出初始字节之和36，多次创建与销毁无错误，ASan/UBSan及Valgrind均无已确认缺陷。不要改变正确输出或删除测试来掩盖问题。
