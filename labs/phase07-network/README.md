# Phase07：Linux网络编程

由TCP字节流、长度帧、UDP边界与故障代理，推进到字节序/选项读回和本地网络诊断。每个实验可独立编译，测试只绑定127.0.0.1:0，不访问外部服务。Lab32的Length仅计Payload，可0–65536；Taskd协议不同，不能混用。

`make verify PHASE=07`只验证基础设施；核心验收逐个`make test LAB=31`至35。阶段还需本人完成[综合问题](REVIEW.md)、[有界故障训练](debug-case/README.md)与真实报告。抓包为可选观察，不要求默认root。
