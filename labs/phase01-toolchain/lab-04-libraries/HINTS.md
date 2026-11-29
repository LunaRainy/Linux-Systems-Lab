# 按需提示

<details>
<summary>Level 1: 分析方向</summary>

分清三条路径：编译器找头文件、链接器找库、运行时加载器找共享对象。哪个阶段报错就检查哪个输入。

</details>

<details>
<summary>Level 2: 实现步骤</summary>

先用同一 scale.h 编译两种库，再让消费者分别链接。用 readelf 检查 NEEDED/RUNPATH，不以“当前目录运行成功”证明发布布局正确。

</details>

<details>
<summary>Level 3: 关键接口片段</summary>

dlsym 错误检查的局部顺序是 `dlerror(); symbol = dlsym(handle, name); error = dlerror();`。只有 error 非空才代表查找错误；保留 handle 到最后一次调用之后。

</details>
