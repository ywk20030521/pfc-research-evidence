---
name: pfc-research-evidence
description: 面向 PFC2D/PFC3D 科研工作流的验证与证据管理 Skill。在研究假设、模型与数据验证、标定与独立验证、敏感性与不确定性、Finding/Evidence 追溯、下一轮实验建议等场景下使用；不负责运行 PFC、通用数据处理与可视化、跨 Skill 用户编排。
agent_created: true
version: 0.1.0
license: MIT
---

# PFC Research Evidence Skill

## Overview

建立从 PFC 模型、仿真运行、数据集和分析结果到科研结论之间的验证与证据层。把自然语言判断转化为带稳定 ID、来源引用、判据、版本、状态、适用范围和局限性的结构化科研记录。

核心原则：Evidence-first、Traceability、Reproducibility、Explicit uncertainty、Falsifiability、Human oversight。结论不得先于证据产生；无法验证的内容必须返回 `UNKNOWN` 或 `NOT_VERIFIED`，不得默认 `PASS`。

## When to use

在以下请求中启用本 Skill：

- 把研究问题转化为结构化假设，并要求可证伪判据；
- 检查模型配置、数值过程、数据完整性与模型版本一致性；
- 对比仿真指标与实验参考数据，区分标定集和独立验证集；
- 设计敏感性试验、管理重复试验与随机种子、评估结论稳健性；
- 创建 Finding、关联 Evidence、记录反证与证据冲突；
- 根据证据缺口提出带判据的下一轮验证任务；
- 审计任一 Finding 是否能追溯到具体 Experiment、ModelVersion、Run、Dataset、Analysis。

不用于：启动 PFC、管理任务生命周期、清洗/绘图/三维渲染、代替用户与跨 Skill 编排。

## Hard boundaries

| 能力 | 主责 Skill | 本 Skill 的行为 |
|---|---|---|
| PFC 进程与命令执行 | Headless / Execution | 不执行，只读消费 Run 状态 |
| 原始数据采集与交付 | Headless / Execution | 消费 Manifest、Dataset、quality_flags |
| 清洗、派生量、统计计算、图表 | Visualization | 消费指标，不重建计算引擎 |
| 用户交互与跨 Skill 调度 | Interaction | 接收决策结果，不绕过审批账本 |
| 验证、Evidence、Finding、反馈 | Research Evidence | 主责 |

强制约束：

- 不得把 `NOT_RUN`、`UNKNOWN`、`WARNING`、`NOT_APPLICABLE` 转换为 `PASS`；
- 不得只凭力比收敛或仿真正常结束宣称物理验证；
- 不得把同一数据的多种绘图当作独立证据；
- 不得隐藏反证或超出数据适用范围外推；
- 不得伪造人工批准、覆盖历史参数版本或删除历史证据。

## Current capability baseline

| 能力 | 状态 | 说明 |
|---|---|---|
| 13 类共享科研对象与通用元数据 | `TESTED` | `scripts/pfc_re/contracts.py`，29/29 单元测试通过 |
| 状态机、错误码、禁止伪 PASS | `TESTED` | `scripts/pfc_re/enums.py`、`validation.py` |
| 稳定 ID、内容哈希、版本历史、幂等、审计日志、JSON 持久化 | `TESTED` | `scripts/pfc_re/store.py` |
| M1 Hypothesis / M2 Verification | `NOT_IMPLEMENTED` | 仅有对象与接口设计 |
| M3 Calibration / M4 Uncertainty | `NOT_IMPLEMENTED` | 仅有对象与接口设计 |
| M5 Finding/Evidence 判定、M6 Research Feedback | `NOT_IMPLEMENTED` | 对象已定义，判定逻辑未实现 |
| 真实 PFC2D/PFC3D 多轮验证 | `NOT_VERIFIED` | 无真实 E2E，不得宣称科学验证完成 |

遇到 M1–M6 请求时，先检查对应模块是否已实现；当前版本必须明确返回 `NOT_IMPLEMENTED`，不得用契约对象冒充验证结果。

## Operating procedure

1. Read `references/data_contract.md` before creating or updating research objects.
2. Read `references/skill_boundaries.md` before deciding whether an action belongs to this Skill.
3. Use `scripts/pfc_re/` for deterministic contract operations. Import it by adding the `scripts/` directory to `sys.path`, or run from a checkout that already exposes the package.
4. Register objects with stable IDs and explicit source references. Use `ResearchLedger.add(..., dedupe_key=...)` for idempotent writes.
5. Validate every object with `validate_object()` and the whole ledger with `ledger.validate_all()`. Treat returned issues as blocking until resolved or explicitly marked `UNKNOWN`.
6. Update objects through `ResearchLedger.update()` with `expected_version`; never mutate sealed content in place.
7. Record generation relations with `add_provenance(source_ref, target_ref, relation)`.
8. Report results with object IDs, schema version, verification status, scope, limitations and counter-evidence. Omitting these fields is an incomplete deliverable.
9. For actions that change models, frozen criteria, historical evidence or trigger high-cost batches, emit a Decision with `human_approval_required=True` and let Interaction handle approval.

Quick start:

```python
from pfc_re import ResearchLedger, ResearchProject, new_id, validate_object

ledger = ResearchLedger("research_ledger.json")
project = ResearchProject(id=new_id("proj"), project_id="demo", name="UCS study")
assert validate_object(project) == []
ledger.add(project, dedupe_key="demo-project")
ledger.save()
```

Run bundled contract tests from the Skill root:

```bash
python -m unittest discover -s tests -v
```

## Resources

### scripts/

`scripts/pfc_re/` contains the stdlib-only reference implementation:

- `contracts.py` — 13 core objects, FileRef, FieldSpec, stable IDs, content hashing;
- `enums.py` — verification states, finding/hypothesis state machines, confidence levels E0–E4, capability statuses;
- `errors.py` — machine-readable error codes and `ContractError.to_dict()`;
- `validation.py` — schema checks, reference integrity, transition checks, fake-PASS guard;
- `store.py` — `ResearchLedger` with versioning, idempotency, append-only audit log, JSON persistence and migration entry points.

### references/

- `data_contract.md` — object fields, common metadata, status semantics and error codes; read when constructing or reviewing research objects.
- `skill_boundaries.md` — audited boundary decisions with the three existing Skills; read when classifying a request or resolving overlap.
- `pr_roadmap.md` — PR-RE-0..7 status and acceptance criteria; read when planning implementation work.
- `technical_report_v0.2.md` — full evidence baseline; read for rationale, risks and interface design.
- `pr_re0_audit.md` — code-level audit and boundary freeze.
- `pr_re1_acceptance.md` — contract test evidence and honest limitations.

### tests/

`tests/test_contract.py` contains 29 unit tests covering schema validation, state machines, provenance, idempotency, versioning and fake-PASS prevention.

## Status vocabulary

Software capability: `IMPLEMENTED` / `TESTED` / `REAL_ENV_VERIFIED` / `NOT_VERIFIED` / `NOT_IMPLEMENTED` / `DEPRECATED`. `TESTED` never implies `REAL_ENV_VERIFIED`.

Verification result: `PASS` / `FAIL` / `WARNING` / `NOT_RUN` / `NOT_APPLICABLE` / `UNKNOWN`. Only explicit evidence and criteria permit `PASS`.

Finding lifecycle: `OPEN → REVIEWED → ACTIONED → VERIFIED`, with branches `REFUTED` / `INCONCLUSIVE` / `SUPERSEDED`.

Confidence levels: `E0` No Evidence, `E1` Exploratory, `E2` Supported within Scope, `E3` Independently Validated, `E4` Robust across Conditions. Levels are versioned and do not imply statistical significance.

## Known limitations

- JSON ledger is a single-process reference implementation; no concurrency lock, transaction or database backend.
- No real PFC Run/Dataset has been mapped into the contract; no scientific verification claim is supported by the current code.
- Upstream Headless manifests lack model-version ID, parameter snapshot, seed, environment and file hashes; mark affected claims `UNKNOWN` or `NOT_VERIFIED`.
- Upstream Visualization outputs lack stable Analysis IDs, dataset refs and algorithm versions; wrap them with provenance before consumption.
- M1–M6 modules are not implemented in this release.
