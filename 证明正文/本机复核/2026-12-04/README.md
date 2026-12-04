# 完整正文：本机原器复核

2026-12-04，按人令在 macOS arm64 上顺序运行此前冻结的 con-leche 与 nanoda。**两份原版校验器均完整接受可读版证明导出；con-leche 另完成五个目标与独立 challenge 的比对。**

| 原器 | 完整结果 | 编排耗时 | time 峰值 RSS |
|---|---|---:|---:|
| con-leche `f619b393` | 216,571 条 solution 声明、52,173 条 challenge 声明；五目标逐条 justified，`--verified`，退出 0 | 165.004 秒 | 3.71 GiB |
| nanoda `7aa17cf6` | 222,121 条环境声明，no errors；五目标存在并打印，退出 0 | 339.265 秒 | 9.10 GiB |

两器的声明计数口径不同：con-leche 数导出声明记录，nanoda 数展开后的环境声明。不能把两个数字不相等解释为漏核。

## 核的哪份材料

来源为 `lsernau/grh-lean@72fead102f663d5c7a407964a13dc0cf9d977207` 的可读版，完整 solution 4,485,867,644 字节，challenge 354,827,875 字节。两个完整文件在解压时和核验后都核对 SHA；执行的两个二进制也与此前冻结指纹一致。见 [汇总.json](汇总.json)。

这是上游已展开的证明导出核验。本轮没有重新构建 Lean/Mathlib 源码，没有修改校验器或证明正文，也没有调用道码或四方鼎。**本道码对完整正文的核验仍未完成。**

## 实际运行方式

在临时目录解压两份 `.ndjson.zst`，核对来源锁里的解压 SHA 后，顺序执行：

```sh
con-leche --verified --jobs=2 --progress=10s --compare challenge.ndjson readable-solution.ndjson
nanoda_bin nanoda-config.json
```

上面两个名称均代表本项目冻结二进制，不是随意从 PATH 选的新版本。原器指纹、源码提交、实际参数和输入 SHA 全部见各自结果 JSON。[nanoda-config.json](nanoda-config.json) 原样保留：只许可 `propext`、`Quot.sound`、`Classical.choice`，拒绝其他公理，启用 Nat/String 扩展，五目标缺名即报错，未开启全部公理许可。

两件各用两线程，关闭 core dump；每五秒采样自己进程树的 RSS，若超过 14 GiB 或一小时则停止并报未完成。本次均未触发停止条件。RSS 最大值取 macOS `/usr/bin/time -l` 的字节计数，五秒采样峰值另存，不混用。

## 判定依据

- Lean：同时要求退出 0、完整声明数、`--verified` 与五个目标逐条比对成功。
- Rust：同时要求退出 0、完整检查成功行、五目标存在，且无跳过公理或打印错误。Rust 本身没有独立 challenge 比对口；五目标的形式比对由 con-leche 实跑承担。
- nanoda 默认不展开打印证明正文，输出中的证明占位是显示设置；在打印之前已执行完整声明核验，不能将显示占位理解为证明项没有检查。

原始 stdout、stderr 和资源记录在本地 `运行记录/2026-12-04-正文原器全核/` 保留。本目录公开副本仅把绝对运行目录/项目根替换成 `RUN_ROOT`/`PROJECT_ROOT`；原始与公开 SHA 均在 [日志来源.json](日志来源.json)。完整解压输入只留 tmp，不复制进 Git 或桌面项目；压缩正文仍在原收存目录。
