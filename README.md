# era

> Roguelike historical generator engine.

给定一个起始世界状态（W0），引擎跨代演化出一段独特的历史。同一个 W0 跑 N 次，跑出 N 条**结构性不同**的政体——这是经验证据，不是营销话术（开发阶段测试：4 条 Skypiea 路径产出**联邦 / 议会民主 / 资本主义 / 法律国家**四种不可互换的政体形态，见 `examples/`）。

每一局 15-30 分钟。玩家扮演世界里某个具体能动者，行动作为输入嵌入物质演化逻辑。

---

## Quick start

```bash
pip install anthropic
export ANTHROPIC_API_KEY=sk-ant-...
python era.py --w0 worlds/asher.md
```

参数：

- `--w0 PATH` 起始世界状态（默认 `worlds/asher.md`）
- `--epochs N` 纪元数（默认 3）
- `--save PATH` 存档路径（默认自动）
- `--model NAME` 模型名（默认 `claude-opus-4-5`）

---

## What it is

一个引擎，输入 W0，输出独特的历史。规则：

- **矛盾必须改变形式，不能消解**——原矛盾换衣服重新出现，不允许一方胜出消解
- **物质约束必须遵守**——财政硬约束、暴力客观性、阶级摩擦、熵增成本、W0 资源物理上限
- **生产力不能停滞**——每纪元必须产出**具体可命名的技术 / 工艺 / 方法创新**，每项标明谁开发、谁掌握、谁被排除
- **不允许 god-mode / 启蒙时刻 / deus ex machina**——任何"突然大家想通了"的解决方式都被禁止

玩家不是 god。玩家是世界里**一个具体能动者**——一个工匠 / 一个祭司 / 一个外来密使 / 一个底层组织者。行动作为物质演化中的**具体动因**喂回引擎。如果行动不合物质条件，会被现实碾过、被阶级捕获、被引擎吞掉。

你能做的：**让一条 adjacent possible 路径而非另一条被走出来。**

---

## 为什么这是 roguelike

- **Permadeath / one-shot run**：一局跑完就完。不能 save-scumming
- **High replay**：同 W0 多次跑 → 结构性不同的终态（见 `examples/`）
- **Discovery**：通过玩学习世界的内在规则
- **Short**：15-30 分钟一局

不是常见 roguelike 那种"地下城+怪物+装备"。是**历史本身**作为 procedural-generated 内容。

---

## Worlds

仓库内三个 W0 模板：

- `worlds/asher.md` — 脊塔城（玄武岩柱 + 白盐物理上限 + 三层法度政体）
- `worlds/skypiea.md` — One Piece 空岛篇 arc 之后（云岛 + Dial + Mantra + 三族）
- `worlds/yuandian.md` — 原典之国（《原典》不可译 + 三派学官 + 农业帝国）

自己写 W0 也行。规则只一条：**写清楚物质约束**（资源上限、人口、地理、外部威胁、内部张力）。模板见上面三个。

---

## Theory（简）

引擎机制是三个传统的合成：

| 来源 | 贡献 |
|---|---|
| **Hegel** | 形式——矛盾必须改变形式而非消解 |
| **Marx** | 边界——物质条件 + 生产力驱动是变迁的双驱动 |
| **Kauffman** | 多样性——在 adjacent possible 中偶然选择 |

完整理论与开发历程是一段从"黑格尔与抽象代数同构吗"出发、绕了七轮回到一条工程指令的研究路径（个人备忘，未公开）。

工程结论：**禁止矛盾消解 + 物质约束 + 生产力驱动 + 玩家偶然选择 = 一个可复现的、有 replay value 的历史生成器**。

---

## Examples

`examples/skypiea_capitalist.md` —— 同一个 Skypiea W0 跑出的"资本主义工坊+雷神教众阶级反对"路径。同 W0 跑别的次数会产出完全不同的政体——这是 replay value 的真实样本。

---

## 现状 / Limitations

Alpha prototype。

- 当前只跑 3 纪元（可改 `--epochs` 但单纪元有 token 上限）
- 没有自动恢复存档；每局必须一次跑完
- 纯 terminal，没有 GUI
- 玩家行动通过自然语言输入，引擎自行解析；行动太脱离物质条件会被吞掉
- 没有多人 / 并行 / 续局机制

---

## License

MIT
