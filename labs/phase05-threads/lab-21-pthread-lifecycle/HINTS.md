# 按需提示

<details>
<summary>Level 1</summary>

先列出每类资源何时可释放：参数、返回对象、joinable句柄、detached完成协议。

</details>

<details>
<summary>Level 2</summary>

为每个线程预分配独立参数。join模式逐个回收；detach模式让工作线程在最后一次访问共享状态前建立明确完成通知，主线程等待全部通知后才释放。

</details>

<details>
<summary>Level 3</summary>

局部错误处理：`int error = pthread_create(&thread, NULL, start, argument); if (error != 0) { /* error 本身即错误编号 */ }`。不要据此忽略部分成功的创建。

</details>
