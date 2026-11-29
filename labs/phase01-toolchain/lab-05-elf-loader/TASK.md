# 实验任务与验收合同

实现以下只读命令，禁止 exec 输入文件或调用 readelf/objdump 代替核心解析：

```text
lab05 inspect ELF_PATH
lab05 maps
```

inspect 成功输出单个 JSON 对象：`class`=64、`type` 为 EXEC/DYN/REL、`entry` 为非负整数、`program_headers`/`section_headers` 为表项数、`sections` 为节名字符串数组、`load_segments` 为对象数组，每项含 `flags`（固定 r/w/x 三字符，无权限用 -）、`filesz`、`memsz`。所有偏移、长度都按 ELF64 小端文件解释；至少支持本课程 GCC 生成的普通 ELF，可明确拒绝扩展编号（PN_XNUM/SHN_XINDEX）和其他架构/字节序，必须诊断具体原因。零节/零程序头的合法对象应按声明的支持范围处理，不能越界。输入最大 16 MiB，本实验不要求实现完整 ELF 安全解析库。

maps 成功输出 `/proc/self/maps` 的原始文本，不包成 JSON；每行保留地址区间、权限、偏移等字段。地址与 PID 是动态的，验收只检查格式与关系。输入、输出与内部状态通过 include/lab05.h 定义；文件由打开者关闭，禁止保留指向已释放映射/缓冲区的节名指针。

正常退出 0；命令语法错误退出 2；打开/读取/格式验证或输出错误退出 1，stdout 不得输出不完整 JSON，stderr 有诊断。空文件、魔数错误、截断头/表、越界偏移、格式不支持都必须安全拒绝。测试会编译固定 .data/.bss/.rodata 的 fixture，再用 Python struct 独立解码期望头字段与段字段，不以学生输出作为答案。

人工补充执行 `readelf -h -l -S build/debug/bin/example05`、`objdump -h build/debug/bin/example05`，把节到段关系画入报告。说明 .bss 的文件与内存占用为何不同。仅查看自己进程，不能读取无关用户进程；无需 root。线程竞态和高吞吐不适用。
