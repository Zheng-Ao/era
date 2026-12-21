# CHANGELOG

每次 prompt 改动写一条。记录：改了什么 / 为了解决什么 failure / 是否解决（看 eval 结果）。

---

## v0.1 — 2026-05-16

**Infrastructure（非 prompt 改动）：**

- 把 engine prompt 从 `era.py` 抽到 `engine_prompt.md`
- 把 player action template 抽到 `player_action_template.md`
- 加 `--runs N` 和 `--no-player` 命令行参数
- 加 `--output-dir` 参数，输出到 `eval_runs/<id>/run_NN.{md,json}`
- 加 `EVAL.md` 评估维度框架

**Prompt：未改动。** 与 v0.0 相同。

**目的：** 为 Phase 1 评估循环建基础设施。下一步是跑 baseline 看引擎在 v0 prompt 下的稳定度。

---

## v0.0 — 2026-05-16

**Initial commit。**

Prompt = 源自早期实验原型 v7（H_transform + 双驱动 + 物质约束 + 生产力强制输出）。

关键约束：
- 矛盾必须改变形式（不消解）
- 双驱动：危机 + 生产力
- 物质约束：财政、暴力、阶级、熵增、资源上限
- 生产力不能停滞（每纪元强制至少 2 项具体创新）

早期探索过程保留在私有研究记录中。
