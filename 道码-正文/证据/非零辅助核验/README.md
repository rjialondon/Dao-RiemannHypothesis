# 非零辅助的实际道码见证小核

2026-12-04。当前十四图实际输出的第10图 `New.LFunction_ne_zero_of_primeRemainder_le._simp_1_1` 已经由 Python 格式桥导出，在冻结上游环境下得到两枚原器接受。只改该图证明体的坏例被两器拒绝。其余十三图与五个最终目标不因本次小核取得数学通过。

对应命题为 `{R : Type u_1} [Zero R] (n : R) [NeZero n] → ((n = 0) = False)`，证明表达为 `eq_false (NeZero.ne n)`，保留命题等式、四层绑定及宇宙参数。当前合订 stdout SHA 为 `9a2030af93d316ec37cfa9b7fa4e4889203d1971c2dd81063adcf35d611bba86`；图10与前轮实际输出完全相同，见 `evidence/current-output-binding.json`。

## 实际核验

| 输入 | con-leche 冻结版 | nanoda 冻结版 |
|---|---|---|
| 从当前道码图导出的正确见证 | `--verified` 接受19条导出声明，退出0 | 核33条展开声明并打印目标，退出0 |
| 同命题、坏证明体 | 目标 theorem 类型不合，退出1 | `self.def_eq(u, v)` 不成立，退出101 |

con-leche 的处理统计含27条内部记录，是其内置 prelude 加入后的口径；19是本输入的导出声明记录数。nanoda 的33是归纳块展开后的环境声明数，三者不混用。脚本在运行前核二进制 SHA 与 `checker-lock.json` 一致，不允许未许可公理、不允许跳过检查。两器每次小跑均小于0.02秒。

坏例只把道码局部项40从 `['应用',35,39]` 改成 `['绑定',0]`：四层 lambda 内交出 `h : NeZero n`，不再交出要求的命题等式证明。类型、声明名、宇宙参数及同组完全不变。导出正例367 Expr，坏例366 Expr是结构去重后的数量差异。独立回读审计核实同命题而证据不同；con-leche 的拒绝直接指向目标 helper。

## 借入环境与信任边界

从原4.5GB流只读到第41,896行，实际前缀2,288,996字节；没有重跑完整正文。8个直接常量根的传递闭包为18条原声明记录、345 Expr。原器自带 `slice-cone.py` 提取，独立审计再按JSON字段遍历，确认恰好这些声明/Expr全部可达且没有缺失常量。

18条借入声明（归纳块按一条计）：`Eq`、`Zero`、`Nat`、`OfNat`、`OfNat.ofNat`、`Zero.zero`、`Zero.toOfNat0`、`False`、`Not`、`False.elim`、`absurd`、`Ne`、`Iff`、`propext`、`eq_false`、`NeZero`、`NeZero.out`、`NeZero.ne`。完整块的类型、构造子、递归器、规则，及各定义/定理的 type/value 均保留，见 `environment-declarations.json`。唯一上游公理为 `propext`。没有把未迁 `New` 主体改成公理，也没有在环境中安装原目标 helper。

桥的仅有数学输入是 `current-daocode.stdout.json` 的图10与 `upstream-dependencies.sparse.ndjson`。它不读 `original-helper.json`、原号对照表或原大流。目标 name/type/value/levelParams/all 全部从实际道码图构造。Python 承担外部格式转换；证明业务图来自道码，18条基础依赖仍借冻结上游，二进制核验仍由原器承担。这里不宣称全链自足或道码原生验器已核全部正文。

nanoda 要求名字、层、Expr 编号连续且结构唯一；桥保留原片全部名字/层，紧缩Expr并按结构复用，再接入45项道码图。`levelParams=[2]` 始终是名字表里的 `u_1`，不是层编号或层值。`adapter-receipt.json` 给出三张映射表。审计以独立规范结构指纹核：18条完整借入声明均未变；新目标与只供审计的原helper在 name/type/value/levelParams/all 上完全一致。原号、格式编号变化不冒充证明变化。

这份环境在“按归纳块成组的声明依赖闭包”意义下最小；不是字节最小：原提取器保留了前缀的4,854个名字和40层，其中有未使用项。它们不是额外声明、定理或公理。

原完整流锁定 SHA 为 `baf221c81749bf4bcbd6cd56238adfb4e8e780c38ef92d6a7ab458d57df36fc1`；本轮没有重新哈希整份大流，整文件身份承接原全核/来源锁。本轮新核提取所读前缀SHA `d0a699a6dfec70a949088813435a86cdf2d1be089b1ff1e2f13421e1d3f7943e`，并验证环境片每一行都是该前缀中按原顺序保留的原字节。固定原稿提交仍是 `72fead102f663d5c7a407964a13dc0cf9d977207`。

## 收存与复跑

自写格式桥、原器编排与独立审计分别收入[导非零辅助](../../工具/导非零辅助.py)、[跑非零辅助原器](../../工具/跑非零辅助原器.py)和[审非零辅助](../../工具/审非零辅助.py)。它们不是证明正文或道码原生核；禁止 Python 优化模式跳过断言，格式桥只接全新输出目录。

本夹保存实际 stdout、借入原环境、原 helper 对照、锁快照、正负导出、四份原器回单和独立审计。回单中的旧绝对路径记录当时现场；工具使用显式参数，不依赖这些旧路径。当前十四图输出另在[三界回单](../整数界与下取整/README.md)；两处 stdout SHA 完全相同。全部是文本，没有原器或四方二进制。

从仓根执行。把 `NEW_OUT` 换为尚不存在的临时目录；两枚本地冻结原器通过 SHA 核对，未重新下载或复制。

```sh
python3 道码-正文/工具/导非零辅助.py --graph 道码-正文/证据/非零辅助核验/current-daocode.stdout.json --environment 道码-正文/证据/非零辅助核验/upstream-dependencies.sparse.ndjson --output-dir NEW_OUT
python3 道码-正文/工具/跑非零辅助原器.py --work NEW_OUT --lock 道码-正文/证据/非零辅助核验/checker-lock.json --nanoda 验器-原/运行记录/2026-12-04-原器最小起跑/Rust-nanoda/bin/nanoda_bin --con-leche 验器-原/运行记录/2026-12-04-原器最小起跑/Lean-con-leche/bin/con-leche
python3 道码-正文/工具/审非零辅助.py --work NEW_OUT --environment 道码-正文/证据/非零辅助核验/upstream-dependencies.sparse.ndjson --graph 道码-正文/证据/非零辅助核验/current-daocode.stdout.json --original-helper 道码-正文/证据/非零辅助核验/original-helper.json --source-lock 道码-正文/证据/非零辅助核验/proof-source-lock.json
```

独立审计可再加 `--original-export /path/to/readable-solution.ndjson` 复核原前缀字节；未提供时明确记本次未重核原字节来源，不影响规范字段对照。接仓复跑结果另收 `接仓复跑/`，原实验回单保持。

上游环境与原 helper 归属继续沿用仓内 `证明正文/随附许可/`、`THIRD_PARTY.md` 及原来源锁。其它目标须按实际表达闭合依赖并分别核验；不据此扩大任何一个完整黎曼目标的通过状态。

## 后续：运行时格式桥已可撤下

同一实际辅助后来取得[道码直接导出独件](../非零辅助独件/README.md)，输出再交两原器，正反例继续通过。本夹保留最初Python桥路线及回单，作为独立对照；当前独件不依赖这件Python桥运行。
