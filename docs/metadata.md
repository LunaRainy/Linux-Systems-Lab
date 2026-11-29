# 实验元数据 schema 1

每实验 `lab.json` 是 UTF-8 JSON 对象。`python3 tools/lab.py audit --complete` 检查字段、文件、阶段和测试名；它不替代人工教学审查或执行测试。

| 字段 | 类型 | 约束 |
|---|---|---|
| schema_version | integer | 1 |
| id | string | 01–50，两位 |
| phase | string | 01–10，每阶段五个连续实验 |
| title | string | 独立教学目的的中文标题 |
| slug | string | 目录英文短名 |
| prerequisites | array of strings | 仅引用较早 id；只是知识依赖，不阻止独立构建 |
| example | string | 仓库相对源文件，不得越界 |
| example_expected | string | 作者预先确定的输出片段，不能使用动态 PID/地址常量 |
| tests | array of strings | acceptance.py 中实际 test_ 方法名，至少6个 |
| capabilities | array of strings | asan/tsan/valgrind/debug/bench 的适用子集 |

骨架必须安全报告未实现。退出77是项目约定，在学生验收中仍是失败，不使用 CTest SKIP_RETURN_CODE。测试可以额外读取由实验构建的库和辅助程序，但不能依赖其他学生实验已实现。

阶段目录中的 REVIEW.md 至少10题；每实验 REVIEW.md 至少3题，其中行为预测及因果分析至少占一半。目录数量、测试方法数量与有效性应分别核查。

可选 `valgrind_probe` 是对象 `{args: [字符串...], stdin: 字符串}`，指定有限且有代表性的有效工作负载。工具在独立临时目录生成固定二进制输入 `input`，支持 `{tmp}`、`{root}`、`{binary}` 和唯一命名资源后缀 `{tag}` 占位符；不经过Shell执行。退出时清理临时文件。没有有限驱动的长期服务不宣称自动Valgrind支持，使用 `valgrind_reason` 说明原因和DEBUGGING中的手动客户端/退出步骤，不能以仅运行help作为内存验收。
