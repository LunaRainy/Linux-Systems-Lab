# 技术原理

Shell 先进行自己的分词、引号及变量展开，再调用程序；`main(int argc, char **argv)` 得到的是已经分开的字符串数组，不是原始命令行。空字符串参数仍占一个位置。ISO C 定义 main 的返回值交给宿主环境；POSIX Shell 用退出状态决定条件分支，Linux 的 wait 状态编码另见后续进程实验。

`stdin`、`stdout`、`stderr` 是 ISO C 的标准流。POSIX 进程通常继承文件描述符 0、1、2，Shell 可在程序启动前重定向它们。正常结果写 stdout，诊断写 stderr，因此 `tool >result.txt` 不会把错误混入数据文件。不要以“stdout 非空”判断成功。

PATH 是 Shell/exec 的程序查找列表，工作目录用于解析相对路径，二者不是同一概念。Linux 权限检查使用有效用户/组及目录搜索权限；有读权限不意味着能执行。环境变量是进程获得的字符串集合，不是全局持久配置。示例只借用 getenv 返回的内存，不释放也不修改；打印失败必须返回失败。

参数解析本身发生在用户态，输出刷新最终可能调用 write 进入内核。工程中退出码是脚本和 CI 的稳定接口。限制本实验只处理 UTF-8 字节串的 ASCII 大小写：非 ASCII 字节原样保留，不假装实现 Unicode 大小写转换。

```mermaid
flowchart LR
    S[Shell 展开与分词] --> A[argv 字符串数组]
    A --> V[验证完整参数]
    V -->|合法| O[stdout 结果和退出 0]
    V -->|非法| E[stderr 诊断和退出 2]
```

查询 `man 3 getenv`、`man 3 strtol`、`man 1 sh`、`man 7 environ`。参考 [POSIX Shell Command Language](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/V3_chap02.html) 与 [Linux environ(7)](https://man7.org/linux/man-pages/man7/environ.7.html)。
