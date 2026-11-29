# 独立故障调查

本实验案例：f43-fd-leak, f43-reopen, f43-blocked-read, f43-zombie, f43-syscalls。症状、工具与资源限制见[中央案例库](../../../debugging/README.md)和cases.json。程序故意有缺陷，不作为普通示例、不进入默认构建，不提前提供完整根因或修复。

在仓库根目录可执行`python3 debugging/reproduce.py f43-fd-leak`。按案例推荐工具运行；未获得工具诊断或环境不支持时记录实际输出，不把“运行了命令”当作已定位。修复后的src核心应通过本实验所有适用验收，并由学习者提交每例现象、假设、证据、根因和复测。禁止通过删掉故障功能、放大超时或改动正确预期掩盖问题。
