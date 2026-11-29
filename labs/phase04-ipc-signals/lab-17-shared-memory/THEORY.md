# 共享字节不自动同步

POSIX 共享内存对象是可供无亲缘进程打开和映射的命名对象。新对象长度为 0，访问前用 ftruncate 设置长度；MAP_SHARED 让映射访问同一后备对象。mmap 返回 MAP_FAILED 表示失败，不能只与 NULL 比较。close 掉 fd 后映射可继续存在，munmap 和 shm_unlink 解决不同生命周期问题。

```text
创建者: create -> size -> map -> 初始化同步对象 -> 写数据 -> 发布
接收者:                          exec -> open -> map -> 等待 -> 读 -> 确认
创建者: 等待确认 -> waitpid -> destroy -> unmap -> unlink
```

内存共享只提供共同存储，不提供访问顺序。pshared 信号量本身必须位于共享区域；把普通进程私有 sem_t 地址传给另一进程没有同步作用。不要在接收端仍等待时销毁信号量。工程上可减少复制，但布局版本、容量、超时和异常退出必须由应用协议约定。

本例的 /dev/shm 检查是 Linux 实现观察，不是 POSIX 路径规定。`msync` 不是线程或进程互斥锁，不能替代同步。[shm_open(3)](https://man7.org/linux/man-pages/man3/shm_open.3.html)、[sem_overview(7)](https://man7.org/linux/man-pages/man7/sem_overview.7.html)，查询 `man 2 mmap`、`man 3 sem_init`。
