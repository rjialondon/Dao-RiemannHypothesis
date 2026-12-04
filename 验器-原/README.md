# 验器·原

这里归拢最早收存的两件独立证明验器：Rust 的 **nanoda** 与 Lean 的 **con-leche**。它们检查形式证明，既不是两种语言的黎曼证明译本，也不是本项目要道码化的数学正文。

| 内容 | 位置 | 分发范围 |
|---|---|---|
| 原器版本与构建锁 | [upstream/lock.json](upstream/lock.json) | 公开 |
| 五题输入与预期 | [baseline/cases.json](baseline/cases.json) | 公开；原字节保持 |
| 首轮五题回单 | [baseline/evidence/](baseline/evidence/) | 公开；历史现场保持 |
| 复跑编排器 | [tools/](tools/) | 公开；只负责编排，不实现数学证明 |
| 两器原许可 | [LICENSES/](LICENSES/) | 公开 |
| 最初的两份完整源码快照 | `上游原版/nanoda-rust/`、`上游原版/con-leche-lean/` | 本地保留，仍不进入 Git |
| 初次收存记录 | `上游收存清单.json`、`上游收存说明.txt`、`上游文件校验.json` | 本地保留，旧记录原字节 |
| 原器构建、成品和原始运行记录 | `运行记录/` | 本地保留，仍不进入 Git |
| 初次项目草稿 | `来时路/道-黎曼猜想.txt` | 本地史料；不作现役状态依据 |

`nanoda` 固定 `7aa17cf6d5aca6a298db935f5a317076db2d1e25`，`con-leche` 固定 `f619b39396be03e2a51ee96aa9ff20f9df6f3b78`。来源及许可见[总归属](../THIRD_PARTY.md)。本目录采用公开内容白名单，归拢不扩大原源码、成品或私有工具链的发布范围。

## 原五题基线

| 输入 | nanoda | con-leche |
|---|---|---|
| 正确恒等证明 | 接受，退出 0 | 接受，退出 0 |
| 合法 PUnit 前缀 | 接受，退出 0 | 接受，退出 0 |
| 恒等证明的错误证明值 | 类型不等，退出 101 | 类型不等，退出 1 |
| 未许可公理 | 许可政策拒绝，退出 1 | 未支持，退出 2 |
| 非法 Prop 投影 | 拒绝，退出 101 | 拒绝，退出 1 |

从项目仓根执行：

```sh
python3 验器-原/tools/replay_baseline.py --nanoda /path/to/nanoda_bin --con-leche /path/to/con-leche
python3 -m unittest discover -s 验器-原/tools -p test_replay_full_corpus.py -v
```

具体构建及五题复跑见[说明](../docs/REPRODUCE.md)。`baseline/cases.json` 的 `fixture` 相对本目录解释，迁位后保持原字节；`baseline` Git 分支已按人令以整理后的 `main` 重立；旧布局快照改由 `baseline-checkers-2026-12-04` 固定保留，见[基线说明](../docs/BASELINE.md)。

## 完整正文

完整输入仍在项目的 [证明正文](../证明正文/README.md)，正文迁移主线在 [道码-正文](../道码-正文/README.md)。两原器已有[本机全核](../证明正文/本机复核/2026-12-04/README.md)与[云端全核](../证明正文/云端复核/2026-12-04/README.md)通过回单。

```sh
python3 验器-原/tools/replay_full_corpus.py \
  --nanoda /path/to/nanoda_bin --con-leche /path/to/con-leche \
  --work /tmp/full-corpus-new-work --out /tmp/full-corpus-new-evidence
```

只在需要完整复验时运行，目录必须尚不存在。[完整正文 Action](../docs/FULL_CORPUS_CI.md)继续只手动触发。历史回单中的旧路径保留当次事实，不当作当前命令；新旧位置见[迁址对照](../docs/目录归位·2026-12-04.md)。
