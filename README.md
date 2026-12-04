# 道·黎曼猜想 · Dao-RiemannHypothesis

[![Upstream checker baseline](https://github.com/rjialondon/Dao-RiemannHypothesis/actions/workflows/checker-baseline.yml/badge.svg)](https://github.com/rjialondon/Dao-RiemannHypothesis/actions/workflows/checker-baseline.yml)

逐步探索用道码（DaoCode）承接形式化证明核验：先核清一条小证明，固化源码、正反例和实测记录，再扩大规则与依赖。

**当前基线：两份未改动的上游核验器已经在 macOS arm64 从源码构建，并检查了同一组五份小输入。道码核验器尚未实现，完整黎曼猜想证明尚未在本项目复跑。**

This repository starts with a reproducible upstream-checker baseline for a future DaoCode implementation. It does not yet contain a DaoCode proof checker or a local verification of the complete Riemann Hypothesis proof.

## Base：2026-12-04

固定对照保留在 [`baseline` 分支](https://github.com/rjialondon/Dao-RiemannHypothesis/tree/baseline)，`main` 用于后续开发。两者从同一基线分出，主支的新提交不会自动改变基线分支，后续不将主支日常改动合回基线。

`baseline` 分支的封存快照基于已通过云端核验的 `081ca92`，只调整 Actions 触发方式和说明；源码锁、五题输入、预期与复跑器保持原样。原始标签 `base-2026-12-04` 继续保留。

| 输入 | Rust / nanoda | Lean / con-leche |
|---|---|---|
| 正确恒等证明 `∀ p : Prop, p → p` | 接受，退出 0 | 接受，退出 0 |
| 合法 PUnit 归纳族前缀 | 接受，退出 0 | 接受，退出 0 |
| 只把恒等证明的 `value` 从 6 改为 0 | 类型不等，退出 101 | 类型不等，退出 1 |
| 另加未许可公理 | 许可政策拒绝，退出 1 | 未支持，停止核验，退出 2 |
| 上游非法 Prop 投影负例 | 拒绝，退出 101 | 拒绝，退出 1 |

PUnit 的显示计数分别为 3 条常量声明和 1 个归纳声明块，不将计数口径混为一谈。Rust 的 101 是上游断言退出方式；Lean 的 2 表示不支持，不能解释为证明错误。

两器是独立的证明检查器，**并非黎曼证明的 Rust／Lean 两种译本**：

- [nanoda](https://github.com/ammkrn/nanoda_lib)，固定提交 `7aa17cf6d5aca6a298db935f5a317076db2d1e25`。
- [con-leche](https://github.com/leanprover/con-leche)，固定提交 `f619b39396be03e2a51ee96aa9ff20f9df6f3b78`。

## 查看与复跑

- [五题定义与预期](baseline/cases.json)
- [当次实测结果](baseline/evidence/results.json)
- [日志来源与路径替换说明](baseline/evidence/provenance.json)
- [构建、复跑与结果口径](docs/REPRODUCE.md)
- [上游版本锁定](upstream/lock.json)
- [分阶段路线](docs/ROADMAP.md)
- [道码改写任务与验收](docs/PORTING_PLAN.md)
- [道码源码、试卷与冻结香炉](道码版/README.md)
- [第三方归属](THIRD_PARTY.md)

已准备好两份指定版本的可执行器时：

```sh
python3 tools/replay_baseline.py --nanoda /path/to/nanoda_bin --con-leche /path/to/con-leche
```

脚本检查输入 SHA256、实际退出码和关键诊断，保留完整新输出。它只编排运行；核验逻辑由 Rust／Lean 原器执行。

公开仓保存小输入、日志、版本索引和复跑工具；`main` 另以 `道码版/` 集中放自己的实现、试卷和冻结香炉发行包。上游 Rust/Lean 完整源码快照、构建二进制、工具链、大缓存及含本机路径的原始回单保存在本地，不收入这份公开基线。

## 改写从哪里开始

现计划以 nanoda 核验核心为第一主线、con-leche 为独立对照：香炉用于日常开发，四方鼎从小切片起同源试编、运行并分别记账。第一批目标是让道码自己核验原恒等证明正反两题；任务、依赖与验收见[改写计划](docs/PORTING_PLAN.md)。目前目录与 macOS arm64 香炉成套成品已就位，最小器件自检通过；证明核验器的道码业务尚未开始。

## 仓内道码入口

```sh
sh 道码版/运行.sh 道码版/试卷/器件自检.dao
```

从仓根执行，预期输出 `42`、退出 0。源码放 `道码版/源码/`，试卷与证据分放旁边，香炉原包与指纹在 `道码版/香炉成品/`。成品仅适用于 macOS arm64，使用原有独立许可；四方鼎尚未收件。

## 云端持续复验

[GitHub Actions](https://github.com/rjialondon/Dao-RiemannHypothesis/actions/workflows/checker-baseline.yml) 仅在手动触发时，从锁定源码构建两器，再跑五题、十次检查。Ubuntu 24.04 x86_64 使用 Rust 1.98.1 与摘要核对过的 Lean 4.36.0；每轮保存构建日志、工具版本和测试回单，保留 14 天。

云端结果单独保存，不覆盖 `base-2026-12-04` 的 Mac 实测。工作流绿色表示这十次退出码与诊断符合基线，未增加题目覆盖范围。

## 成果怎么站稳

每一步保留规则、源码、正确例、反例、实际输出、版本和未覆盖范围。数学对象按精确定义处理；近似数值相等不能充当证明中的相等。测试能发现错误，不自动构成核验器正确性的数学证明。
