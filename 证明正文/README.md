# 上游数学证明正文

2026-12-04 后续已完成 [本机原器全核](本机复核/2026-12-04/README.md)：冻结 Rust/Lean 校验器均接受完整正文；con-leche 另完成五目标比对。以下来源锁与文件核收回单保留初次收存时点；新实跑证据单独成册，本道码仍未核验全文。

2026-12-04 收件。这里独立保存**供校验器检查的数学证明**；[道码-验器](../道码-验器/README.md) 保存已有校验片段，[道码-正文](../道码-正文/README.md) 承接本项目的证明迁移主线。已收正文不等于本道码已经核过正文。

本次选定 [lsernau/grh-lean](https://github.com/lsernau/grh-lean/tree/72fead102f663d5c7a407964a13dc0cf9d977207) 的缩短版，固定提交 `72fead102f663d5c7a407964a13dc0cf9d977207`，以及 [MIT 对应收存页](https://math.mit.edu/~drew/shortgrh/) 发布的可读版 solution 和共用 challenge。不是原始一千七百万行版本，也不是 con-leche 自身正确性的证明库。

## 从哪里读

| 内容 | 位置 | 用处 |
|---|---|---|
| 完整上游源码快照 | `上游源码/grh-lean-72fead102f663d5c7a407964a13dc0cf9d977207/` | 原字节保存可读版和紧凑版，以及许可、说明、依赖锁；未改写 |
| 可读版导读 | [grh/GUIDE.md](上游源码/grh-lean-72fead102f663d5c7a407964a13dc0cf9d977207/grh/GUIDE.md) | 顺着数学正文的结构阅读 |
| 五个定理入口 | [grh/src/Main.lean](上游源码/grh-lean-72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/Main.lean) | 看要证明什么、证明接向哪里 |
| 命题定义 | [grh/src/Statements.lean](上游源码/grh-lean-72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/Statements.lean) | 明确命题与 Mathlib 定义的关系 |
| 校验器实际输入 | [Release 压缩正文](https://github.com/rjialondon/Dao-RiemannHypothesis/releases/tag/proof-corpus-2026-12-04)；本地 `校验正文/readable-solution.ndjson.zst` | 完整可读版证明项及其导出依赖，压缩保存 |
| 命题比对输入 | [同一 Release](https://github.com/rjialondon/Dao-RiemannHypothesis/releases/tag/proof-corpus-2026-12-04)；本地 `校验正文/challenge.ndjson.zst` | 固定五个待比对目标，不能单独当作证明 |
| 上游说明与记录 | `来源证据/` | 原页面、声明展开、小型构建/核验日志、上游 SHA 清单 |
| 本地版本与核收结果 | [来源锁.json](来源锁.json)、[文件校验.json](文件校验.json)、[独立复核.json](独立复核.json) | 分清收了什么、依据是什么、实际核到哪里 |

上游源码共 1,627 件：MIT 源文件清单覆盖的 1,625 件逐件匹配 SHA-256；另两件根 LICENSE、README.md 匹配固定提交的 GitHub blob。可读版 `src/` 有 803 份 Lean 文件、477,124 物理行；紧凑版有 794 份、112,827 行，均含注释和空行。

## 固定的数学目标

五个入口名来自同版 `comparator.json`，不会拿校验器自己的测试命题替代它们：

| 声明名 | 类型名 |
|---|---|
| `riemannHypothesis` | `RiemannHypothesis` |
| `riemannZeta_eq_zero_re` | `RiemannZetaZerosOnLine` |
| `LFunction_ne_zero_of_half_lt_re` | `DirichletLNonvanishingRightOfHalf` |
| `LFunction_eq_zero_re` | `DirichletLZerosOnLine` |
| `LFunction_eq_zero_re_of_isPrimitive` | `PrimitiveDirichletLZerosOnLine` |

同版声明允许 `propext`、`Classical.choice`、`Quot.sound`。这是上游目标的公理约定；本轮没有更改道码校验器目前的空许可表。`Challenge.lean` 的 `sorry` 用于待比对命题占位，不能拿它冒充 solution，也不应据此把真正 solution 直接判成有占位漏洞。

## 版本与收件边界

源码依赖 Lean `v4.35.0`、Mathlib `56a005855ea17e0b0958f73ec801ae140b0a1679`；其余依赖的固定修订也记在来源锁里。它们与本项目原器基准所用 Lean 4.36.0 分开登记，不能混称同一套工具链。

**已保存完整上游源码及固定依赖清单；没有下载 Lean/Mathlib 的依赖源码、构建缓存或这版工具链。** 导出文件是上游提供给独立校验器的含依赖输入，不能据此称源码离线构建环境已经齐全。本轮也没有执行上游构建脚本。

可读版导出解压为 **4,485,867,644 字节**，challenge 为 **354,827,875 字节**。两者只保留 `.zst`，核收时流式解压核对长度和 SHA-256，不落数 GB 的解压件。紧凑版源码已收；它的另一份大导出只登记远端地址与摘要，本次不重复下载。原始一千七百万行项目另作来路线索，不混入本套版本。

源码保留原 Apache-2.0 LICENSE、NOTICE、ATTRIBUTION；MIT 页面没有另行给导出物声明一份“MIT 许可证”。导出涉及 Lean/Mathlib 及证明项目的来源，不能仅凭下载域名替它们定许可。

## 怎样复核收件

从本项目仓根执行：

```sh
python3 证明正文/工具/核收.py
```

需要 `python3` 与 `zstd`。默认只读并输出；`--回单 /tmp/正文核收.json` 可另存新回单。脚本只查文件存在、字节数、SHA 和 zstd 解码完整性，不判断证明正确性，不调用 Rust/Lean/道码核验器。

`文件校验.json` 是本次文件核收；`来源证据/` 内的构建与核验通过记录来自上游，不能计作我们本机实跑。本项目当前仍只有受限的道码校验片段，未承接完整宇宙参数、归纳/递归器、投影、商等规则，也未通过这套大输入的规模验收。

初次收存接入的是**真实正文和目标**；后续本机原器复核现已通过，本道码完整核验尚未执行。后续按[道码正文迁移计划](../道码-正文/迁移计划.md)承接定义、引理及推导；验器按正文需要补足，不把工具改写进度计作正文迁移。

## 公开收存与下载

2026-12-04 后续人令“正文，也推去仓”：完整数学源码 1,627 件已直接收入 Git，原文件与许可保持不改。两份 `.ndjson.zst` 原字节上传至[本仓正文 Release](https://github.com/rjialondon/Dao-RiemannHypothesis/releases/tag/proof-corpus-2026-12-04)；压缩件不塞入普通 Git 历史，也不拆散伪装成小文件。下载页面与上游原始日志仍只留本地，现有本机复核回单照常公开。

克隆仓库后，从仓根执行即可补收两个大输入，下载后自动核对长度与 SHA：

```sh
python3 证明正文/工具/取正文.py
```

只查看下载清单可加 `--仅看`。若还需复跑初次文件核收的全部项目，加 `--补来源证据` 从原来源补收小证据；页面若变动将报摘要不合，不会覆盖已有件。`来源锁.json`、`文件校验.json` 保留初次收存时点，当前分发入口见[发布索引.json](发布索引.json)。 远端源码逐件结果见[源码核验](远端源码核验.json)，附件大小、摘要和公开下载检查见[发布回单](发布回单.json)。

Release 随附 `proof-corpus-licenses.tar.gz` 与 `SHA256SUMS`；同份许可/出处目录在 [随附许可](随附许可/README.md)。这次公开的是数学源文、已展开证明数据及其来源许可，没有公开四方鼎或任何本项目四方编译产物。`baseline` 分支保持冻结；主支原器归入 `验器-原/`，手动 Actions 只修入口路径，触发方式不变。
