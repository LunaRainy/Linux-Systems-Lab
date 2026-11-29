# 测试输入与控制条件

任务ID及期望值由tests/acceptance.py独立定义。API测试在TemporaryDirectory编译探针并限时运行；信号量/屏障用于控制条件，不通过延长sleep规避并发缺陷。
