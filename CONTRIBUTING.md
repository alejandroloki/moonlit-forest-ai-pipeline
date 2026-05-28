# Contributing

欢迎提交 PR，一起把这套 AI 短片流水线做得更稳更快。

## 开发原则

- 小步提交：每个 PR 聚焦单一问题
- 可复现：说明输入、命令、输出
- 不提交敏感信息：API key、账号、草稿隐私数据

## 提交流程

1. Fork + 新建分支
2. 修改代码与文档
3. 本地至少跑通：
   - `python produce.py tts`
   - `python assemble.py`
4. 提交 PR，附：
   - 改动说明
   - 关键日志
   - 前后效果（截图或短视频）

## PR 命名建议

- `feat: ...` 新功能
- `fix: ...` 问题修复
- `docs: ...` 文档更新
- `refactor: ...` 重构
