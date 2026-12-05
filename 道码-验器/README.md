# 道码证明核验器

2026-12-05：当前主线转到道码核验器。按[验器施工计划](../docs/PORTING_PLAN.md)推进，正文的手抄成果与交接仍见[正文关系网](../道码-正文/关系网.md)。

现役第十七段已能核验十进制自然数字面，与零、后继及 Nat.rec 互通。完整正文逐行核过 44 项，在第 640 行遇到带索引的 Nat.le 递归族。[十七段规则与实测](说明/十七段.md)

核验业务道码在 `源码/`；`试卷/` 各阶段留独立题和生成工具；`证据/` 按阶段保留，当次来源与输出摘要不覆盖旧卷。香炉发行包与许可在 `香炉成品/`，只适用于macOS arm64。四方鼎源码、成品及中间件不公开。

从项目根：

```sh
sh 道码-验器/运行.sh 道码-验器/源码/核验导出.dao 验器-原/baseline/fixtures/identity-good.jsonl
python3 道码-验器/工具/核文件.py /path/to/readable-solution.ndjson
python3 道码-验器/试卷/七段/验行流.py
python3 道码-验器/工具/验首段.py
python3 道码-验器/工具/验小尺.py
python3 道码-验器/试卷/三段/边界/验重入.py
```

`验首段.py` 兼容旧名，默认现役 521 题；回单写新tmp，结论读输出JSON。编译产物运行另用其 `--compiled` 参数，必须和编译回单中的源码签对应。编译本身不能代替实际核验。

完成一轮文件回归后，可把同一份回单中所有明确接受和判无效的题逐份交给两原器。工具核对完整题集、输入签和本机冻结器件签，保存双方各自的退出码与诊断。本段对拍显式启用 nanoda 的自然数扩展。复跑此前关闭扩展的题集时省略该选项。以下路径从仓根起算，结果写入新目录。

```sh
checker_dir=验器-原/运行记录/2026-12-04-原器最小起跑
python3 道码-验器/工具/对拍已判题.py /path/to/回单.json \
  --nanoda "$checker_dir/Rust-nanoda/bin/nanoda_bin" \
  --con-leche "$checker_dir/Lean-con-leche/bin/con-leche" \
  --nat-extension --output /path/to/本轮原器对拍
```

仍缺一般条件 imax 比较、递归与嵌套归纳、投影、大 Nat/String 和完整正文核验。[完整覆盖清单](../docs/FULL_PORT_COVERAGE.md)逐项登记，不宣称完整Lean内核或黎曼证明。旧段验收见[首段](说明/首段.md)、[二段](说明/二段.md)；旧输入需要配当期源码，不因新规则改变旧证据。
