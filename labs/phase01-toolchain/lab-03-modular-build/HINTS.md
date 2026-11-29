# 按需提示

<details>
<summary>Level 1: 分析方向</summary>

把解析、计算、格式化和程序编排分成四个翻译单元。为每个模块列出直接包含的头文件，而不是互相 include 所有东西。

</details>

<details>
<summary>Level 2: 实现步骤</summary>

先画依赖图，再在独立 Debug 目录构建两次。检查第二次没有重编译。修改一个 .c 和一个 .h 分别观察对象变化，不能先 make clean。

</details>

<details>
<summary>Level 3: 关键接口片段</summary>

格式化局部检查可用 `snprintf(buffer, capacity, "%" PRId32 "\n", value)`，注意返回值大于等于 capacity 表示截断；应在对外暴露结果前检测。

</details>
