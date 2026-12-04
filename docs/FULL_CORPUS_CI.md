# 完整正文 · 双原器云端核验

入口：[GitHub Actions / 完整正文 · 双原器核验](https://github.com/rjialondon/Dao-RiemannHypothesis/actions/workflows/checker-full-corpus.yml)。选择 `Run workflow`，在 `baseline` 上复跑本轮封存，或在 `main` 上复跑开发版。基线身份见[说明](BASELINE.md)。提交、PR、定时任务均不会启动它。

本工作流独立于原五题基线；`baseline` 分支保持封存；主支原五题及预期不变，原五题工作流只随目录调整入口路径。这里只编排原 Rust/Lean 校验器，不调用或发布四方鼎，也不扩大道码实现的核验覆盖。

首轮云端实跑已经通过：见 [2026-12-04 完整回单](../证明正文/云端复核/2026-12-04/README.md)。两器均退出 0，含构建整轮约 34 分钟；原始小回单已收入仓库。

## 固定输入与执行顺序

1. 从 `验器-原/upstream/lock.json` 读取两器提交、Rust 工具链与 Lean 4.36.0 构建工具链；核对源码 HEAD 和 Lean 工具链压缩包摘要，从源码构建 Linux 原器。
2. 从同仓 `proof-corpus-2026-12-04` Release 下载两份完整导出。`证明正文/发布索引.json` 与 `来源锁.json` 必须一致；压缩件及解压件的字节数、SHA256 均需正确。
3. 串行单线程运行 con-leche、nanoda。第一器核验失败仍运行第二器；下载、摘要或构建不成立则不伪造数学结论。
4. 核验结束重算正文摘要，保存实际退出码、诊断、资源用量与本轮 Linux 成品指纹。Linux 成品不要求与 Mac 二进制摘要相同。

导出由 Lean 4.35.0 生成；这与 con-leche 使用 Lean 4.36.0 构建是两件事。此工作流不重新构建 Lean 数学源码及 Mathlib，只检查已锁定的完整证明导出。

## 通过条件

| 校验器 | 必须同时满足 |
|---|---|
| con-leche | 退出 0；启用 `--verified`；接受正文 216,571 个声明记录及命题卷 52,173 个记录；五个目标逐一由正文说明成立 |
| nanoda | 退出 0；报告 `Checked 222121 declarations with no errors`；五目标均存在；只打印许可的三条公理；无跳过公理或打印错误 |

五目标为 `riemannHypothesis`、`riemannZeta_eq_zero_re`、`LFunction_ne_zero_of_half_lt_re`、`LFunction_eq_zero_re`、`LFunction_eq_zero_re_of_isPrimitive`。公理许可为 `propext`、`Quot.sound`、`Classical.choice`；不启用允许任意公理的选项。

两器的声明计数口径不同：nanoda 包括展开的构造器、递归器等环境声明。命题卷自身留有五个待证目标，不能单独视为完整证明。con-leche 比对其目标类型和依赖；nanoda 独立核完整正文并要求五目标存在，没有另做命题卷比对。

## 资源与证据

使用标准 `ubuntu-24.04` runner。每器最多 40 分钟，RSS 超过 12 GiB 时终止；若可见 cgroup 更小，则预留 1 GiB。整份任务上限 120 分钟。下载、解压前检查磁盘，禁止 core dump，两器不同时占内存。

内存不足、超时、未支持、许可拒绝、正文拒绝、启动失败、诊断不符分开记录。资源不足不等于数学证明错误，单独退出 0 也不算通过。

每轮保留小型 artifact `checker-full-corpus-linux-<run_id>-<attempt>`，14 天后按 GitHub 保留规则到期。其中包括构建日志、版本锁、输入摘要、两器标准输出/错误、每秒 RSS、结构化 `replay/results.json`。不上传正文、校验器成品、工具链或构建缓存。若任务被取消或整机失去响应，artifact 也可能来不及上传，此时 Actions 的失败状态不能当作完成核验。

根结果要求 `completed=true` 且 `all_accepted=true`。`daocode_full_proof_checked=false`、`lean_proof_source_rebuilt=false` 明示本轮边界。云端实跑回单独立保存，不能拿本机已通过替代云端结果。

## 本地复跑编排器

```sh
python3 -m unittest discover -s 验器-原/tools -p test_replay_full_corpus.py -v
python3 验器-原/tools/replay_full_corpus.py \
  --nanoda /path/to/nanoda_bin --con-leche /path/to/con-leche \
  --work /tmp/full-corpus-new-work --out /tmp/full-corpus-new-evidence
```

工作目录和证据目录必须尚不存在、彼此不嵌套。已有完整解压件时可加 `--local-input-dir /path/to/inputs`；此模式会重核解压件摘要，并明确注明没有重核压缩件。

Python 脚本只负责取件、摘要、进程管理和结果判定；数学核验由两件原版校验器执行。
