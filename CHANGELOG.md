# CHANGELOG

## 0.1.0 — 2026-11-27

- 按 WorkBuddy skill-creator 框架初始化并重构为独立 Skill `pfc-research-evidence`。
- 新增 `SKILL.md`：运行时规范、触发场景、硬边界、能力状态、操作流程与资源索引。
- 内置 `scripts/pfc_re/` 参考实现：13 类科研对象、状态机、错误码、内容哈希、版本历史、幂等账本、审计日志、JSON 持久化、迁移入口。
- 内置 `references/`：数据契约、职责边界、PR 路线图、V0.2 技术报告、PR-RE-0/1 证据。
- 内置 `tests/test_contract.py`：29 项单元测试全部通过。
- 诚实基线：M1–M6 为 `NOT_IMPLEMENTED`，真实 PFC 端到端为 `NOT_VERIFIED`。
- 开源仓库初始化：新增 `.gitignore`、CONTRIBUTING、CODE_OF_CONDUCT、SECURITY、VERSIONING、Issue/PR 模板与 contract-tests CI；首次推送到 `ywk20030521/pfc-research-evidence`。
