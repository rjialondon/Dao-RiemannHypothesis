# 复现这份基线

首次本地基线平台为 macOS 26.6.2、arm64。下文保留其构建方法。新增的 Linux 云端运行按第 5 节记录，以对应 Actions 回单为准。命令从仓库根执行。

## 1. 取得固定源码

```sh
mkdir -p .work
git init .work/nanoda
git -C .work/nanoda remote add origin https://github.com/ammkrn/nanoda_lib.git
git -C .work/nanoda fetch --depth=1 origin 7aa17cf6d5aca6a298db935f5a317076db2d1e25
git -C .work/nanoda checkout --detach FETCH_HEAD

git init .work/con-leche
git -C .work/con-leche remote add origin https://github.com/leanprover/con-leche.git
git -C .work/con-leche fetch --depth=1 origin f619b39396be03e2a51ee96aa9ff20f9df6f3b78
git -C .work/con-leche checkout --detach FETCH_HEAD
```

这里故意固定提交，不自动跟进上游 `master`。已有目录不应重复初始化或覆盖，应先检查其版本与本地改动。

## 2. 编译

Rust 本轮使用 Cargo／rustc 1.98.1，按原 `Cargo.lock` 构建：

```sh
CARGO_HOME="$PWD/.work/cargo-home" CARGO_TARGET_DIR="$PWD/.work/target-nanoda" cargo build --manifest-path .work/nanoda/Cargo.toml --release --locked --jobs 2
```

Lean 需要官方 `leanprover/lean4:v4.36.0`，与仓库的 `lean-toolchain` 一致。本轮下载 arm64 macOS 官方工具链到临时目录，摘要见版本锁定文件；没有修改全局环境。本轮仅构建检查器目标，未构建整个一致性证明工程的全部目标或 Mathlib。

在指定版本的 `lake` 可用后：

```sh
cd .work/con-leche
LEAN_NUM_THREADS=2 lake --no-cache --no-ansi --fail-fast build con-leche
cd ../..
```

## 3. 检查五份输入

```sh
python3 验器-原/tools/replay_baseline.py --nanoda .work/target-nanoda/release/nanoda_bin --con-leche .work/con-leche/.lake/build/bin/con-leche
```

也可指定一处尚不存在的输出目录：

```sh
python3 验器-原/tools/replay_baseline.py --nanoda /path/to/nanoda_bin --con-leche /path/to/con-leche --out /path/to/new-run
```

复跑器只编排现成程序；不下载依赖、不编译、不实现数学规则。它核对输入哈希，使用严格配置，单案限时 30 秒，保存完整 stdout、stderr 和实得退出码。验收还要求出现预定关键诊断，不能用同一个退出码遮住不同原因。输出会另立，不覆盖历史证据。

Rust 使用空公理许可表、`unsafe_permit_all_axioms=false`、`unpermitted_axiom_hard_error=true`、单线程，关闭 Nat/String 扩展。Lean 使用 `--verified --jobs=1`。非标准公理在 Lean 中返回 2（未支持），在 Rust 中返回 1（许可政策拒绝），两者按各自类别记录。

## 4. 记录的准确范围

本次恒等证明题为手写的格式 3.1.0 JSONL，具有合法项结构。坏题只把最后的证明值引用改为 `Prop`，仍是可读的结构；两器均因类型错误拒绝。未调用近似数值计算。

公开日志中的本机绝对路径改成明确占位符；每份日志的原件 SHA256 和公开版 SHA256 分列在 `验器-原/baseline/evidence/provenance.json`。原件回单的摘要保存在 `results.json`，原件本身留在本地。占位符命令是历史记录，不应原样粘贴执行；实际复跑使用本页命令或脚本。

首次 Rust 运行曾因输出目的地未配置而出现打印公理的排版错误，随后只调整展示选项再跑；未改变证明输入、公理政策或源码。首次 Lean 解包使用了不兼容 macOS tar 的参数，修正解包方式后继续；官方压缩包摘要核对通过。原始设置失败现场保存在本地，本仓选录最终构建与五题核验的日志。

本轮没有完整黎曼证明输入，没有全量内核测试，也没有核验器正确性的独立数学证明。上游两个实现的共同结果是这一批小样的对照依据，不是对所有输入的等价性证明。

## 5. GitHub Actions 云端构建

工作流为 [checker-baseline.yml](../.github/workflows/checker-baseline.yml)，只保留手动触发，不随提交或 PR 自动运行。进入仓库 **Actions → Upstream checker baseline → Run workflow**，选择 `baseline` 可复验固定基线，选择 `main` 可复验主支当前状态。

`baseline` 已按后续人令以整理后的 `main` 重立，两者在本次封存时同点，均使用本页的 `验器-原/` 路径；之后 `main` 继续开发，日常提交不会自动同步到基线。固定标签为 `baseline-proof-port-2026-12-04`；旧布局及旧分支提交由 `baseline-checkers-2026-12-04` 保留。题目、预期、版本锁和五题复跑器本体均保持原字节，具体身份见[基线说明](BASELINE.md)。

每轮在 Ubuntu 24.04 x86_64 的新环境中：

1. 从 `验器-原/upstream/lock.json` 读取两份源码提交，取回后核对 HEAD；核对 con-leche 的 `lean-toolchain`。
2. 用 rustup 安装明确版本 `1.98.1-x86_64-unknown-linux-gnu`；下载官方 Lean 4.36.0 Linux 压缩包，核对 SHA256 后解包。
3. 依次从源码编译 nanoda、con-leche，仅构建检查器目标，核对受版本管理的源码没有改动。不会把工具链内附的成品 con-leche 当成本次构建结果。
4. 调用同一复跑器，输入摘要、严格配置、退出码、关键诊断均不放宽；总工作流限时 30 分钟，单案仍限时 30 秒。
5. 无论成功失败，都尝试上传现有日志与回单，命名 `checker-baseline-linux-运行号-尝试号`，保留 14 天。未完成的构建不能算作十次检查符合预期。

下载该轮 artifact 后查看 `replay/results.json`：要求 `completed=true`、`all_expected=true`、共 10 条结果。其余包括 `runner.txt`、`toolchain-versions.txt`、`source-commits.txt`、原版本锁、安装/构建日志、每题原始输出及可执行文件哈希。这里只上传小证据，不上传编译器、二进制、完整源码或缓存。

源码提交、Rust 版本、Lean 资产摘要和 Actions 引用已固定；系统镜像的补丁、系统 C 编译器和 Python 版本仍可能变化，会逐轮记录。不同机器产物不要求二进制哈希相同。工作流使用只读仓库权限，无需配置自家令牌；第三方 Actions 固定完整提交号。Python 与 shell 只负责构建和验收编排，数学核验仍由上游两器完成。
