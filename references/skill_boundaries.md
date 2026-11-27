# Skill Boundaries — 职责边界裁定

代码级审计证据见 `pr_re0_audit.md`；上位架构见 `technical_report_v0.2.md` §2。

## 1. 唯一归属

| 能力事项 | Headless / Execution | Visualization | Interaction | RE-Skill |
|---|---|---|---|---|
| PFC 进程与命令 | 主责 | 不负责 | 调度 | 不负责 |
| Run 状态与恢复 | 主责 | 不负责 | 协调 | 只读消费 |
| 原始数据采集 | 主责 | 不负责 | 定义需求 | 定义验证数据要求 |
| 清洗与派生量 | 提供数据 | 主责 | 调度 | 检查口径 |
| 图表与三维渲染 | 不负责 | 主责 | 调度 | 不负责 |
| 模型/数据/数值验证 | 提供元数据 | 提供数据检查 | 协调 | 主责 |
| 标定与独立验证 | 提供运行数据 | 提供指标 | 协调 | 主责判定 |
| 敏感性与不确定性 | 执行批次 | 描述统计 | 协调 | 主责设计与解释 |
| Finding / Evidence | 不负责 | 提供分析结果 | 组织工作流 | 主责 |
| 下一轮验证建议 | 提供执行能力 | 提供分析能力 | 用户确认与调度 | 提供证据驱动建议 |

## 2. 已裁定的重叠

- **Headless Manifest**：已有 PFC 版本、输出文件清单与质量标记；缺模型版本 ID、参数快照、随机种子、环境与哈希。RE 通过 ModelVersion/Run/Dataset 对象补齐，不重做采集。
- **Visualization Analysis**：有 18 类分析与物理量指标；缺 analysis_id、dataset_ref、algorithm_version，无标定/不确定性模块。RE 消费指标并用契约包装，不重建绘图/统计引擎。
- **Interaction M5/M6**：M5 是规则式分层诊断，M6 是 CSV 指标计算和质量闸门；均不是证据账本。RE 不复用 `correction_proposals` 作为推荐引擎，也不重建批准账本。
- **证据引用语义**：Interaction 的 `evidence_refs` 是 artifact/task ID；RE 的 `Evidence` 是带方向、来源版本和声明的对象。两者转换必须在 PR-RE-5 明确定义。

## 3. 禁止行为

- 不启动 PFC、不管理 Run 生命周期；
- 不做通用清洗、绘图或三维渲染；
- 不取代 Interaction 的用户沟通、审批与跨 Skill 调度；
- 不在无数据、无判据、无来源时输出科学结论；
- 不把拟合良好写成物理验证成功；
- 不覆盖历史模型参数版本、不删除历史证据、不静默改变已冻结判据。
