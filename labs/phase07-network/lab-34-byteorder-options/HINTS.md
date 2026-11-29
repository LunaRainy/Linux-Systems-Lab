# 三级提示

<details><summary>Level1：明确外部可验证的字节</summary>
用纸笔写出固定整数的大端6字节，避免把双方相同错误当正确。选项则必须分别记录请求值和读回值。</details>
<details><summary>Level2：先校验再创建</summary>
解析完全部参数，创建TCP Socket，逐项设置、逐项读回，只有全部成功后输出JSON。清理路径不依赖执行到了哪一个选项。</details>
<details><summary>Level3：局部API</summary>
`int enabled=1; setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &enabled, sizeof enabled);`必须检查返回。getsockopt前把socklen_t初始化为实际对象大小，返回后核对长度。</details>
