# 分级诊断提示

<details>
<summary>Level 1</summary>

先确定操作发生时对象是否仍有效，再检查访问范围，最后检查分配前的整数计算。

</details>

<details>
<summary>Level 2</summary>

记录分配、别名转移、使用和释放的时刻；对照检测器的分配栈与释放栈。修复后把正常路径和失败清理路径分开跑内存检查。

</details>

<details>
<summary>Level 3</summary>

独立ASan构建可用`-fsanitize=address,undefined -fno-omit-frame-pointer`；普通Debug另用`valgrind --leak-check=full --error-exitcode=99`，不要把两者叠在同一进程。

</details>
