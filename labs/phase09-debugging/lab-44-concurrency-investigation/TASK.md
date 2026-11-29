# 实验合同

实现`lab44 MODE TASKS`，MODE=race/deadlock/condition/lifetime，TASKS=0～100000。每种模式都是对应故障的安全修复驱动，保持两个工作线程并用规定同步原语处理编号0～TASKS-1，输出JSON{mode,completed,joined,ids}，completed=TASKS，joined=2，实际完成的ids无遗漏/重复。race修复共享状态同步；deadlock保留双锁交互并消除循环等待；condition保留受锁保护谓词等待，0任务时仍正常唤醒退出；lifetime保留堆参数在线程使用期间有效并恰好释放一次。

成功0、参数错误2/仅stderr、资源/输出错误1。禁止单线程替代、sleep补丁、强制取消任意线程或直接输出range作为执行账本。故障库与修复程序分离，先保存失败证据再实施修复。ASan/UBSan与TSan分别验证：生命周期错误通常需要前者，数据竞争需要后者；一个工具不能替代另一工具的保证。
