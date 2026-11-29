# 按需提示

<details>
<summary>Level 1</summary>

先识别所有冲突读写，并画出哪一个同步操作使它们有序。不要把运行时间当成同步机制。

</details>

<details>
<summary>Level 2</summary>

mutex版本在每次更新时遵守同一锁协议，最终读在join后。atomic版本将共享对象本身声明为原子类型，使用原子读改写，不混入普通访问。

</details>

<details>
<summary>Level 3</summary>

局部接口形状是 `atomic_fetch_add_explicit(&counter, 1, memory_order_relaxed)`；它仅保护这个原子对象，不能用于证明其他对象已经可见。

</details>
