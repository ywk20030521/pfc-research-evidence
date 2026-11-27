# pfc-research-evidence

PFC Research Evidence Skill（RE-Skill）——PFC2D/PFC3D 科研验证与证据管理 Skill。

本包按 WorkBuddy skill-creator 框架构建，包含 `SKILL.md`、可执行契约实现、按需加载的参考文档和单元测试。

## Current status

| 能力 | 状态 |
|---|---|
| 13 类共享科研对象与账本 | `TESTED`（29/29 单元测试） |
| 状态机、错误码、禁止伪 PASS | `TESTED` |
| M1–M6 科学模块 | `NOT_IMPLEMENTED` |
| 真实 PFC2D/PFC3D 多轮验证 | `NOT_VERIFIED` |

契约测试通过不代表科学验证成立。当前版本不产生 Finding，也不宣称模型验证通过。

## Layout

```text
pfc-research-evidence/
|-- SKILL.md                    # 运行时规范
|-- README.md
|-- LICENSE                     # MIT
|-- CHANGELOG.md
|-- scripts/
|   `-- pfc_re/                 # 标准库参考实现
|       |-- contracts.py
|       |-- enums.py
|       |-- errors.py
|       |-- validation.py
|       `-- store.py
|-- references/
|   |-- data_contract.md
|   |-- skill_boundaries.md
|   |-- pr_roadmap.md
|   |-- technical_report_v0.2.md
|   |-- pr_re0_audit.md
|   `-- pr_re1_acceptance.md
`-- tests/
    `-- test_contract.py
```

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Repository

Primary repository: https://github.com/ywk20030521/pfc-research-evidence

## Install

Clone the repository and copy the skill directory into the user-level Skill directory:

```bash
git clone https://github.com/ywk20030521/pfc-research-evidence.git
cp -r pfc-research-evidence ~/.workbuddy/skills/
```

On Windows the installed path is:

```text
C:/Users/L/.workbuddy/skills/pfc-research-evidence/
```

安装后需重启会话或按宿主提示使新 Skill 生效。

## License

MIT
