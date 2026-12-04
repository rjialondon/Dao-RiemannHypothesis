# 道·黎曼猜想 · Dao-RiemannHypothesis

**主目标：把证明本身道码化。** 从已固定的数学原文出发，逐段承接定义、命题、引理、依赖与推导见证，让道码表达并构造这份证明。

原版验器和已有道码验器保留为核验、对照工具。验器新增规则与证明迁移分开记账；五个目标和两条临界线推导的实际原项已能由道码构造，完整证明的依赖仍在迁入。本原四层绑定已有通用模型小验；不把它、原器全文通过或道码验器试题数计作五目标证明完成量。

## 四处材料

| 目录 | 放什么 | 当前状态 |
|---|---|---|
| [验器-原](验器-原/README.md) | nanoda / con-leche 原版验器的来源锁、五题基线、复跑工具、许可；本机原源码与成品也在此组内，继续只留本地 | 两原器已完成本机与云端完整正文核验 |
| [道码-验器](道码-验器/README.md) | 原 `道码版/`：已有道码校验片段、试卷、回单和冻结香炉包 | 七形项、具体宇宙层、前序简单声明及归约；200 文件场景、226 小尺已有两链记录，尚非完整 Lean 内核 |
| [证明正文](证明正文/README.md) | 固定版上游数学原文、完整导出、许可、来源和原器核验回单 | 原件保持原字节，目录不改名 |
| [道码-正文](道码-正文/README.md) | 证明本身的道码表达、推导、依赖映射和迁移证据 | 五目标八图与整数界二十五图分别实跑，共覆盖32条原声明。完整数学核验待闭合。 |

This project aims to port the mathematical proof itself into DaoCode. A DaoCode executable now constructs the five original top-level proof terms and the two critical-line reductions. Decoded source agreement has been checked, and the full mathematical environment remains incomplete. A four-binder construction has passed a separate generic-model check, not verification of the actual Riemann targets. The upstream proof export has passed both original checkers locally and in GitHub Actions; the full DaoCode proof-body port remains incomplete.

## 从正文开始

参照为 `lsernau/grh-lean` 的固定可读版，提交 `72fead102f663d5c7a407964a13dc0cf9d977207`。上游数学源码 1,627 件已入仓；完整压缩导出在[正文 Release](https://github.com/rjialondon/Dao-RiemannHypothesis/releases/tag/proof-corpus-2026-12-04)。来源、许可与依赖锁见[正文说明](证明正文/README.md)。

**正文主线使用四方鼎成品在本地编译。** 工具放 `道码-正文/本地工具/四方鼎成品/`，编译产物放 `道码-正文/本地产物/`；两夹整夹忽略，不进 GitHub。公开源码与核验记录按既定边界收录。

施工先读[正文施工纸](道码-正文/施工纸.md)：从 `Main.lean` 五目标及 `Statements.lean` 的原命题写主干与真实调用，缺谁回原稿补谁，已齐分支再向上接回。依赖未齐可暂不能编译，不预建空文件或空益块；完整依赖图边迁边长，不把先学会独立证明黎曼作为开工条件。逐段安排见[道码正文迁移计划](道码-正文/迁移计划.md)，项目主次见[路线图](docs/ROADMAP.md)。

每段留下原符号和版本、精确命题、道码源码、推导见证、依赖、公理及实际核验结果。中文改名、有限数值试算、复播原导出不能代替证明迁移。原器也不会直接读取任意 `.dao`；可核验见证的输出与源表达之间的对应关系需要实际建立。

首轮实际源码、缺件和结果见[关系网](道码-正文/关系网.md)与[首轮回单](道码-正文/证据/首轮/README.md)。随后已把 `New.grh` 的正模数数值构造编成可直接运行的道码业务成品；[启动说明](道码-正文/运行说明.md)与[独立执行回单](道码-正文/证据/独立执行/README.md)另记。局部数值执行不表示完整证明已迁完。继续推进后，`New.grh` 的1,936项真实本体表达已用道码构造并逐字段对上原图；[本体项图回单](道码-正文/证据/半平面项图/README.md)单独留证，该首段278项声明环境当时待迁。随后[六辅助合订](道码-正文/证据/半平面六辅/README.md)已把六份真实证明体接进同一成品，当时348个外部声明仍缺。再续[单侧界与判据](道码-正文/证据/单侧界与判据/README.md)后，九图逐字段对应、单文件独立执行通过，617个外部声明仍待齐；尚未报数学核验通过。 最新[两辅助与层参](道码-正文/证据/两辅助与层参/README.md)已加入同一成品，十一图当时10内接；后续[整数界与下取整](道码-正文/证据/整数界与下取整/README.md)已扩到十四图13内接，724外部声明待齐。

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

## 最近的片段核验

[非零辅助](道码-正文/证据/非零辅助核验/README.md)已从实际道码生成图，经格式桥与冻结上游环境，取得两原器的接受；同命题坏证明被两边拒绝。这是第一条真实辅助的局部见证核验，不扩大到十四图整体或五个最终目标。

同一辅助又已做成[道码直接导出见证的独件](道码-正文/证据/非零辅助独件/README.md)，运行时无需Python格式转换；源码、源锁、原器正反例及启动说明均已收存。四方鼎和机器成品继续只留本地。

整数界匹配定义已接回，随后迁入数据尺度存在、指数处余项界和数据三项估计。十八图整件实跑和逐字段对照通过，现有17条内接及843项外部待接声明。 [十八图回单](道码-正文/证据/整数界三件/README.md)

五个实际目标、两条临界线推导已由道码独件构造并逐字段对照。整数界侧接回星号不等式等七条原声明。 [五目标回单](道码-正文/证据/五目标原项/README.md) · [整数界下层回单](道码-正文/证据/整数界下层/README.md)
