# 道·黎曼猜想 · Dao-RiemannHypothesis

[![Upstream checker baseline](https://github.com/rjialondon/Dao-RiemannHypothesis/actions/workflows/checker-baseline.yml/badge.svg)](https://github.com/rjialondon/Dao-RiemannHypothesis/actions/workflows/checker-baseline.yml)

逐步探索用道码（DaoCode）承接形式化证明核验：先核清一条小证明，固化源码、正反例和实测记录，再扩大规则与依赖。

**当前进度：道码已能自行核验七形项（Sort/BVar/Pi/Lambda/App/Let/Const）、无参数具体宇宙层和前序定义/定理/不透明声明。200 个文件场景在冻结香炉与四方鼎编译产物上均符合预期；原 Rust/Lean 基准保留不动。本道码尚未实现完整 Lean 内核，也未核验完整黎曼正文。**

This repository now includes a bounded DaoCode proof-checker fragment for Sort/BVar/Pi/Lambda/App/Let/Const with concrete universes and sequential checked declarations, alongside the frozen upstream-checker baseline. The DaoCode implementation does not yet implement the complete Lean kernel or verify the full RH corpus. Separately, the frozen Rust/Lean reference checkers have passed both local and GitHub Actions full-corpus runs; con-leche also matched all five target statements.

数学正文已另收在 [证明正文/](证明正文/README.md)：固定版 Lean 可读/紧凑源码，以及可读版完整证明导出和命题比对导出。原件与解压后摘要均已核对；这次收存不增加道码规则覆盖，也不代表本道码已验证全文。按后续人令，1,627 件固定版数学源码已收入 `main`；两份完整压缩导出在[同仓正文 Release](https://github.com/rjialondon/Dao-RiemannHypothesis/releases/tag/proof-corpus-2026-12-04)，原许可、来源、摘要和核收工具一并提供。

本机原器全核已完成：[完整回单](证明正文/本机复核/2026-12-04/README.md)。冻结 con-leche 接受完整正文并比对五目标，约 165 秒；冻结 nanoda 独立接受完整正文，约 339 秒。两者均退出 0；这份成绩属于原版校验器，未计入道码规则覆盖。

云端原器全核也已通过：[2026-12-04 回单](证明正文/云端复核/2026-12-04/README.md)。两器从固定源码现场构建后，各用单线程串行核全文，均退出 0；con-leche 约 548 秒，nanoda 约 1,018 秒。含构建整轮约 34 分钟，标准 Ubuntu runner 即可完成。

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
- [全量迁移覆盖清单](docs/FULL_PORT_COVERAGE.md)
- [独立收存的数学证明正文](证明正文/README.md)
- [道码源码、试卷与冻结香炉](道码版/README.md)
- [第三方归属](THIRD_PARTY.md)

已准备好两份指定版本的可执行器时：

```sh
python3 tools/replay_baseline.py --nanoda /path/to/nanoda_bin --con-leche /path/to/con-leche
```

脚本检查输入 SHA256、实际退出码和关键诊断，保留完整新输出。它只编排运行；核验逻辑由 Rust／Lean 原器执行。

公开仓保存小输入、日志、版本索引和复跑工具；`main` 另以 `道码版/` 集中放自己的实现、试卷和冻结香炉发行包。上游 Rust/Lean **校验器**完整源码快照、构建二进制、工具链、大缓存及含本机路径的原始回单保存在本地，不收入这份公开基线；新公开的**数学正文源码**单独放在 `证明正文/上游源码/`，不要混作校验器源码。

## 改写从哪里开始

现计划以 nanoda 核验核心为第一主线、con-leche 为独立对照：香炉用于日常开发，四方鼎从小切片起同源试编、运行并分别记账。第一批目标是让道码自己核验原恒等证明正反两题；任务、依赖与验收见[改写计划](docs/PORTING_PLAN.md)。第三段接常量、def/thm/opaque、前序声明可见性与δ展开，让后续证明引用已核定义；新增44份独立原器对照题。文件矩阵200例、单元小尺226项均两链符合预期。具体规则、旧题分类变化及未接能力见[三段说明](道码版/说明/三段.md)。

## 仓内道码入口

```sh
sh 道码版/运行.sh 道码版/源码/核验导出.dao baseline/fixtures/identity-good.jsonl
python3 道码版/工具/验首段.py
```

从仓根执行，首条预期 JSON `status=accepted`。结论必须读 JSON，不能只看进程退出 0。源码放 `道码版/源码/`，试卷与[阶段证据](道码版/证据/三段/汇总.json)分放旁边；香炉原包在 `道码版/香炉成品/`。成品仅适用于 macOS arm64，使用原有独立许可。四方鼎只在隔离副本同源验证，仓内收其指纹和回单，不收编译器或产物。

## 云端持续复验

[GitHub Actions](https://github.com/rjialondon/Dao-RiemannHypothesis/actions/workflows/checker-baseline.yml) 仅在手动触发时，从锁定源码构建两器，再跑五题、十次检查。Ubuntu 24.04 x86_64 使用 Rust 1.98.1 与摘要核对过的 Lean 4.36.0；每轮保存构建日志、工具版本和测试回单，保留 14 天。

云端结果单独保存，不覆盖 `base-2026-12-04` 的 Mac 实测。工作流绿色表示这十次退出码与诊断符合基线，未增加题目覆盖范围。

另有独立的[完整正文 · 双原器核验](https://github.com/rjialondon/Dao-RiemannHypothesis/actions/workflows/checker-full-corpus.yml)，同样只手动触发：从锁定源码重新构建两器，核对正文压缩包与解压后 SHA256，再串行核完整导出。con-leche 另比对全部五个目标命题；nanoda 使用明确的三公理许可。用法、资源边界与回单见[完整正文云端复验](docs/FULL_CORPUS_CI.md)。

## 成果怎么站稳

每一步保留规则、源码、正确例、反例、实际输出、版本和未覆盖范围。数学对象按精确定义处理；近似数值相等不能充当证明中的相等。测试能发现错误，不自动构成核验器正确性的数学证明。
