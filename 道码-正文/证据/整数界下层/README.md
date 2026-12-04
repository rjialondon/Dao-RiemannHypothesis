# 整数界下层七项

从[十八图](../整数界三件/README.md)的实际引用往下接七件，共迁六个定理和一个 `def / abbrev / safe`。固定原稿提交为 `72fead102f663d5c7a407964a13dc0cf9d977207`，以下行号相对 `grh/src/New/Reduction/`。

| 道码源码 | 原声明与位置 | 本次实际承接 |
|---|---|---|
| [原数据存在](../../源码/半平面要件/整数界下层/原数据存在项图篇.dao) | `New.eventually_exists_data`，`Data/Existence.lean:898` | 4,632项。沿充分大尺度、可采纳数据及所需素数存在取得原存在证。 |
| [尺度存在匹配定义](../../源码/半平面要件/整数界下层/尺度存在匹配定义项图篇.dao) | `New.eventually_exists_data_scales.match_1_1`，`OneSidedBound.lean:79–80` | 2,161项。保留对存在证和各字段的实际解包、原定义身份及值根。 |
| [素数余项对数幂界](../../源码/半平面要件/整数界下层/素数余项对数幂界项图篇.dao) | `New.eventually_abs_primeRemainder_le`，`Zeros/PrimeNumberTheorem.lean:217` | 1,118项。保留 d≠2、q 与 d 互素和自然数幂 B，取得对数幂余项界，原父推导分别用于 q₀ 与 1。 |
| [星号不等式](../../源码/半平面要件/整数界下层/星号不等式项图篇.dao) | `New.star_inequality`，`MainInequality.lean:87–156` | 25,846项。对 D，构造足够多短整形式像的独立族，分别估计格余体积与指数，用长整形式下界比较，再以维数和误差约束取得 `D.m·D.totalRemainder ≤ D.f·D.a·D.logB⁵`。 |
| [总余项等式](../../源码/半平面要件/整数界下层/总余项等式项图篇.dao) | `New.Data.totalRemainder_eq`，`PrimeSums.lean:177` | 566项。保留总余项分解所用等式。 |
| [地点计数系数](../../源码/半平面要件/整数界下层/地点计数系数项图篇.dao) | `New.Data.f_eq_card_aPlaces_mul`，`PrimeSums.lean:83` | 84项。保留 `D.f = #D.aPlaces · P.q₀.totient`。 |
| [余项绝对差界](../../源码/半平面要件/整数界下层/余项绝对差界项图篇.dao) | `New.abs_primeRemainder_sub_le`，`Zeros/PrimeNumberTheorem.lean:116` | 2,728项。保留下取整差界对原双点变化界的实际调用。 |

## 实编、实跑与原项对照

入口是[整数界下层合订卷](../../源码/整数界下层合订卷.dao)。实编退出0，耗时 **515.62秒**。成品118,489,904字节，复制到空目录设置 `PATH=/nonexistent` 后运行 **2.140秒** 并退出0。实际业务源锁27件。

二十五图合计86,923个局部表达，原号去重67,688项。24条内部连接、1,166项外部待接声明。已复读69,603条原始表达、名字及层记录，并核对1,190条直接声明完整原记录。上轮冻结全流摘要继续沿用。新七条父调用均按原常量、原实参及完整应用位置核对，指数处余项的两次应用分别保留。前十八图与既有实际输出逐字段相同。

详见[独立构图与原调用](独立构图与原调用.json)、[运行回单](回单.json)、[编译回单](编译回单.json)、[原流提取回单](原流提取回单.json)及[声明账](待迁常量.json)。完整数学核验待外部环境闭合。

仓根可直接运行本地成品或用配置复验。重编用既有 `道码-验器/工具/编四方.py`、冻结四方、clang 和新输出路径，本次限时600秒。

```sh
"./道码-正文/本地产物/整数界下层-20261204/二十五图合订"
python3 道码-正文/工具/核正文合订.py --配置 道码-正文/证据/整数界下层/合订复验配置.json --输出 /private/tmp/二十五图复核-新一轮
```

## 下一层

- 数据存在接 `New.Parameters.exists_eventually_isLargeScale`、`New.Parameters.IsLargeScale.exists_isAdmissibleData` 与 `New.eventually_exists_data_of_isAdmissibleData`，其素数选择另接 `New.exists_prime_modEq_one_log_mem`。
- 素数余项界接 `New.integral_primeRemainder` 与 `New.abs_primeRemainder_exp_sub_le`。
- 星号不等式接 `New.Data.enough_forms`、`New.Data.span_short_integralRamified_eq_top`、`New.Data.indexLe_normalizedPoincare`、`New.TwistedLattice.covolumeLe_of_normSqAt_le` 和 `New.Data.integral_forms_long`。

[五目标八图](../五目标原项/README.md)另有实编成品，上下共享的 `New.grh` 逐字段一致。两件的实际声明名键合计覆盖32条原声明，1,198项外部声明待接。见[上下原项并账](上下原项并账.json)。
