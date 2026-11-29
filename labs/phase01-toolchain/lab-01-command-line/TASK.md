# 实验任务与验收合同

实现 `lab01 --name NAME [--repeat N] [--upper]` 及 `lab01 --help`。

| 输入 | 契约 |
|---|---|
| --name NAME | 必须且只出现一次；NAME 可为空，最大 4096 字节 |
| --repeat N | 可选，只出现一次，完整十进制整数 1～1000，默认 1 |
| --upper | 可选，只出现一次，仅将 ASCII a-z 转为 A-Z |
| --help | 独立使用，stdout 包含 Usage 和所有选项，退出 0 |

选项允许任意顺序。每次重复输出 NAME 后一个换行。输出不得加前缀。无参数、未知选项、重复选项、缺值、超长 name、数字带尾随字符或越界均退出 2，只向 stderr 输出诊断。输出错误退出 1（例如 stdout 关闭）。解析失败前不得输出半份结果。禁止调用 system/popen 或启动外部解析器。允许 ISO C 的 strtol、fwrite、ctype（调用前转换为 unsigned char）。

接口 `int lab01_run(int argc, char **argv)` 返回上述进程退出码；argv 的字符串由运行库所有，只读借用。若使用堆缓冲，函数在所有分支释放。完整要求见 include/lab01.h。核心实现保留在 src/main.c。

自动验收覆盖帮助、空/缺参数、ASCII 与二进制安全边界、重复、非法数值及标准流隔离；完整完成还需手动执行 `PATH=/nonexistent ./build/debug/bin/lab01 --name hello`、在临时目录运行程序，解释结果不依赖 PATH 和工作目录。此实验不创建线程或套接字，因此并发竞争、网络性能不适用。
