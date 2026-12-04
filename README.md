# 道·黎曼猜想 · Dao-RiemannHypothesis

**主目标：把证明本身道码化。** 从已固定的数学原文出发，逐段承接定义、命题、引理、依赖与推导见证，让道码表达并构造这份证明。

原版验器和已有道码验器保留为核验、对照工具。验器新增规则与证明迁移分开记账；当前尚无已完成迁移的正文 `.dao`，不把原器全文通过或道码验器的试题数计作正文完成量。

## 四处材料

| 目录 | 放什么 | 当前状态 |
|---|---|---|
| [验器-原](验器-原/README.md) | nanoda / con-leche 原版验器的来源锁、五题基线、复跑工具、许可；本机原源码与成品也在此组内，继续只留本地 | 两原器已完成本机与云端完整正文核验 |
| [道码-验器](道码-验器/README.md) | 原 `道码版/`：已有道码校验片段、试卷、回单和冻结香炉包 | 七形项、具体宇宙层、前序简单声明及归约；200 文件场景、226 小尺已有两链记录，尚非完整 Lean 内核 |
| [证明正文](证明正文/README.md) | 固定版上游数学原文、完整导出、许可、来源和原器核验回单 | 原件保持原字节，目录不改名 |
| [道码-正文](道码-正文/README.md) | 证明本身的道码表达、推导、依赖映射和迁移证据 | 新立主线，先画准确依赖，再落第一份真实正文切片 |

This project aims to port the mathematical proof itself into DaoCode. The original checkers and the existing partial DaoCode checker support that work. The upstream full proof export has passed both original checkers locally and in GitHub Actions; no completed DaoCode proof-body port is claimed yet.

## 从正文开始

参照为 `lsernau/grh-lean` 的固定可读版，提交 `72fead102f663d5c7a407964a13dc0cf9d977207`。上游数学源码 1,627 件已入仓；完整压缩导出在[正文 Release](https://github.com/rjialondon/Dao-RiemannHypothesis/releases/tag/proof-corpus-2026-12-04)。来源、许可与依赖锁见[正文说明](证明正文/README.md)。

下一步围绕 `Statements.lean`、`Main.lean` 和 `New/Main.lean` 理清五个数学目标及其证明依赖，再选真实正文中的一条小引理，迁完整前提与推导。逐段计划见[道码正文迁移计划](道码-正文/迁移计划.md)，项目主次见[路线图](docs/ROADMAP.md)。

每段留下原符号和版本、精确命题、道码源码、推导见证、依赖、公理及实际核验结果。中文改名、有限数值试算、复播原导出不能代替证明迁移。原器也不会直接读取任意 `.dao`；可核验见证的输出与源表达之间的对应关系需要实际建立。

## 已有核验工具怎样用

从仓根运行已有道码验器的小证明入口：

```sh
sh 道码-验器/运行.sh 道码-验器/源码/核验导出.dao 验器-原/baseline/fixtures/identity-good.jsonl
python3 道码-验器/工具/验首段.py
```

结论读输出 JSON，不能只看进程退出 0。香炉成品适用于 macOS arm64，保留原许可；四方鼎只在本地独立验证，编译器、运行时及其产物仍不公开。

已有两件原器成品时，可复跑五题十次检查：

```sh
python3 验器-原/tools/replay_baseline.py --nanoda /path/to/nanoda_bin --con-leche /path/to/con-leche
```

完整正文已有[本机回单](证明正文/本机复核/2026-12-04/README.md)与[云端回单](证明正文/云端复核/2026-12-04/README.md)。云端两器均退出 0，con-leche 另比对全部五目标；含构建整轮约 34 分钟。该成绩属于原版验器，不表示道码正文已迁完。

## 云端与封存

- [原器五题 Action](https://github.com/rjialondon/Dao-RiemannHypothesis/actions/workflows/checker-baseline.yml)
- [完整正文双原器 Action](https://github.com/rjialondon/Dao-RiemannHypothesis/actions/workflows/checker-full-corpus.yml)及[使用说明](docs/FULL_CORPUS_CI.md)
- [现役 baseline 分支](https://github.com/rjialondon/Dao-RiemannHypothesis/tree/baseline)：按人令以整理后的 `main` 重立，固定标签为 `baseline-proof-port-2026-12-04`；之后主支继续开发，基线不自动跟随。
- 旧基线完整保存在 `baseline-checkers-2026-12-04`，原 `base-2026-12-04` 标签也不动；[基线身份与用法](docs/BASELINE.md)分开记录。

两份 Action 均只手动触发，日常提交不自动长跑。主支已更新入口路径，旧基线题目、预期、来源锁、历史输出与数学原文保持；[迁址对照](docs/目录归位·2026-12-04.md)说明旧路径怎样查。

核验器支线的详细任务继续保存在[验器改写计划](docs/PORTING_PLAN.md)与[验器覆盖清单](docs/FULL_PORT_COVERAGE.md)，不再作为项目总主线。第三方归属见 [THIRD_PARTY.md](THIRD_PARTY.md)，施工和发布边界见 [AGENTS.md](AGENTS.md)。
