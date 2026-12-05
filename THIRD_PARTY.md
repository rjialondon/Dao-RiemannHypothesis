# 第三方来源与归属

数学正文另有独立来源，见 [证明正文来源锁](证明正文/来源锁.json)。`lsernau/grh-lean` 固定提交 `72fead102f663d5c7a407964a13dc0cf9d977207` 的本地完整快照原样保留根及两版 LICENSE、NOTICE、ATTRIBUTION（Apache-2.0）。后续按人令公开数学正文：固定源码原字节入 Git；MIT 提供的两份压缩导出原字节作为同仓 Release 附件，附上游出处、摘要及[许可包](证明正文/随附许可/README.md)。页面与上游日志仍只作本地收存；未把 MIT 域名解作 MIT 许可证，也不以源码一份许可覆盖所有依赖。

两份原器的版本、许可证与构建环境见 [验器-原/upstream/lock.json](验器-原/upstream/lock.json)。本仓当前不再分发两器完整源码或二进制。

## nanoda

- 作者／项目：上游 `ammkrn/nanoda_lib` 项目及其贡献者。
- 来源：https://github.com/ammkrn/nanoda_lib
- 固定提交：`7aa17cf6d5aca6a298db935f5a317076db2d1e25`
- 许可证：[该版本原始 Apache-2.0 文本](验器-原/LICENSES/nanoda-Apache-2.0.txt)。该版本未附单独 `NOTICE` 文件。

本仓使用的上游测试资料：

| 本仓文件 | 原路径 | 处理 |
|---|---|---|
| `验器-原/baseline/fixtures/upstream-proj-from-prop.jsonl` | `test_resources/ProjFromProp/export` | 原字节复制 |
| `验器-原/baseline/fixtures/upstream-punit-prefix.jsonl` | 同上 | **截取原文件前 26 行**，止于完整 PUnit 归纳族；是本项目制作的前缀样本，不冒称上游独立正例 |

完整上游文件对应其 `src/tests/util.rs` 中的预期失败测试。本仓保留完整负例并单独记录前缀提取行为。

## con-leche

- 作者／项目：上游 `leanprover/con-leche` 项目及其贡献者。
- 来源：https://github.com/leanprover/con-leche
- 固定提交：`f619b39396be03e2a51ee96aa9ff20f9df6f3b78`
- 许可证：[该版本原始 Apache-2.0 文本](验器-原/LICENSES/con-leche-Apache-2.0.txt)。该版本未附单独 `NOTICE` 文件。

本基线运行该器并记录结果；它使用与 nanoda 相同的五份输入。仓内没有复制其数学证明库或原生辅助实现。

## 本次手写样本

`identity-good.jsonl` 是本项目手写的序列化恒等证明；`identity-bad-proof.jsonl` 仅修改其证明值引用；`identity-unpermitted-axiom.jsonl` 在正例后增加一个未许可公理。三者的元数据明确标记手写身份。

`identity-reference.lean` 仅解释恒等证明的含义，没有被用来导出这些 JSONL 文件。日志与复跑脚本属于本项目实验记录；第三方许可证不据此自动扩大到本仓所有自写内容。

## 香炉发行成品

`道码-验器/香炉成品/包/香炉-macos-arm64.tgz` 原字节取自作者公开仓 [WangTian 固定提交](https://github.com/rjialondon/WangTian/tree/8bb5d36b2d1cede499923c2e10f3e4440dd10d92/香炉成品)，本轮按项目作者要求独立收进本仓，不附其源码。

版权归 Jia Runzhang，成品使用原有独立许可，见 [许可原文](道码-验器/香炉成品/许可.txt)。本仓所附两份 Apache-2.0 不扩大到香炉，也不因其随仓而改变下游使用条款。出处、原包及逐件摘要见 [来源登记](道码-验器/香炉成品/来源.json)。

## 道码首段改写

`道码-验器/源码/核验/小核.dao` 和 `表示/导出.dao` 依据上述固定 nanoda 的 `tc.rs`、`expr.rs`、`level.rs`、`parser.rs`、`name.rs`、`env.rs` 等局部规则改写，保留其 Apache-2.0 来源与许可文本；不是上游原字节源码。主要修改是以道码列/籍和显式编号表达上下文、项与回单，限定四形规则及资源边界，新增严格字段验证。符号对应及限制见 [首段说明](道码-验器/说明/首段.md)。

`输入/严格JSON.dao` 为本项目新写的严格解析实现；首段入口、制样及编排脚本为本项目工作。con-leche 用作独立规则审查与原器对照，未复制其内核实现或证明来冒称道码也已形式化证明。新增题目为手写结构输入，元数据明确未由 Lean 导出；重复原基线题只作复跑入口，不计为新的数学成果。

## 道码第二段改写

同一锁版继续承接 `expr.rs::inst`、`tc.rs` 的应用/Let推型、βζ、定义相等、证明无关性、函数η及 `level.rs` 的无参数具体层规则。道码保留开放de Bruijn环境，专门实现移位/防捕获代入；不照搬原器闭合局部变量的前提。规则来源、限制与实际考题见 [二段说明](道码-验器/说明/二段.md)。新增35份导出题由本项目独立制样，两原器只作外部对照，不由道码调用代算。原许可和归属保持。

第三段另据同锁定 nanoda `parser.rs` 的 Const/Defn/Thm/Opaque、`env.rs::get_declar/get_declar_val`、`tc.rs::infer_const/unfold_def/check_declar` 改写前序声明与δ规则；con-leche 作独立审读和对照。两器 theorem 透明性的实现差异见三段说明。道码实现及实测不自动继承原器的正确性证明。

第八段的 Bool 与 Nat 输入分别截取自已锁定 con-leche 仓库 tests/e2e/eta_partial_ctor_bad.ndjson 的前 35 行、tests/e2e/eager_open_nat.ndjson 的前 51 行。保留原字节，只取首个归纳声明组。构造子判定参照冻结 nanoda 的 src/inductive.rs 中 check_ctor 和 is_valid_ind_app，工程规则用道码实现。[con-leche 许可](验器-原/LICENSES/con-leche-Apache-2.0.txt) · [nanoda 许可](验器-原/LICENSES/nanoda-Apache-2.0.txt)

第九段沿用上述 Bool 片段，改动规则元数据、分支返回值与恒等函数输入域，用于核对各验器的判定。道码消去器按族与构造子的绑定次序重建签形，参考同一冻结 nanoda 的 src/inductive.rs。[试卷与出处](道码-验器/证据/九段/README.md)

第十段的层与 K 规则对照冻结 nanoda 的 src/inductive.rs 中 large_elim_test、large_elim_test_aux 和 init_k_target。十段组合题自行构造导出记录，另有一题从已收存的 Eq 首组只翻转 K 标记。[规则、试卷与证据](道码-验器/说明/十段.md)

第十一段的基础保留名、Eq、Empty 与 False 的签形参考冻结 con-leche 的 ConLeche/Kernel/Basis/Names.lean、Eq.lean、Empty.lean 与 False.lean。道码按已核族与构造子信息独立登记并计算。十一段另截取冻结完整正文前 65 行供首个 Quot 记录对照。[试卷与证据](道码-验器/证据/十一段/README.md)

第十二段由道码重建商类型四签形，参照冻结 con-leche 的 ConLeche/Kernel/Basis/Quot.lean，并对照 nanoda 的 src/quot.rs 与 src/tc.rs 的 reduce_quot。真实前缀来自已收存可读版导出。[规则与回单](道码-验器/说明/十二段.md)

第十三段参照冻结 nanoda 的 src/inductive.rs 中的 check_ctor、check_positivity1、large_elim_test_aux 及 src/tc.rs 的 reduce_rec。正文前缀来自已收存的可读导出，新增正反例及字段小尺在本项目构造。[规则范围](道码-验器/说明/十三段.md)

第十四段的符号层比较参照冻结 nanoda 的 src/level.rs 中的 simplify、leq_core 和 subst_level，max 片段在道码中按零赋值下界与各参数偏移独立实现。HAdd 前缀取自已收存可读导出，投影正反例参考两原器的 infer_proj 与投影守则。[本段规则](道码-验器/说明/十四段.md)

第十五段字段投影依同一冻结版本中 nanoda 的 infer_proj、reduce_proj 与 con-leche 的投影守则对照。第 299 和 337 行前缀逐字节取自仓内登记的可读导出，沿用其来源与许可。其余投影输入沿用十四段试题或对该题单字段改写。[规则和试题](道码-验器/说明/十五段.md)

第十六段复用冻结的 Nat 样本及已登记的可读导出前缀，在道码内重建次前提与计算规则。双子树试题由项目独立构造，原器回单分别保留。第 407 与 420 行前缀沿用已收正文来源与许可。[直接递归](道码-验器/说明/十六段.md)

第十七段对照冻结 nanoda 的 parse_decimal_fast、自然数字面类型与构造子转换，以及冻结 con-leche 的 verified 模式。真实正文前缀和重编引用号的 Nat、Nat.le 两组沿用原导出的来源与许可。十进制按位核验与前驱运算由道码实现。[规则及回单](道码-验器/说明/十七段.md)

第十八段继续使用同一份冻结导出中的 Nat.le 和正文前缀。Distance 为改变结果宇宙后的测试变体，Twins 是本项目构造的双索引递归题。两套原验器各自对同一输入作出判定。[实测与试题](道码-验器/说明/十八段.md)

第十九段参照冻结 nanoda 的 level.rs 与 con-leche 的 Kernel/Level.lean，按零与正值分支核宇宙层。第 1009、2732、3255 行的小样保留声明的传递依赖并重编引用号，沿用冻结正文的来源与许可。[规则与对拍](道码-验器/说明/十九段.md)

第二十段抽取第 3575 行和第 4075 行声明的传递依赖并重编引用号，另将第 3255 行样本的证明值改为 Sort 0 作负例。这三份导出沿用冻结正文来源与许可。[试卷清单](道码-验器/试卷/二十段/清单.json)

第二十一段试卷沿用冻结正文的 Eq、HEq 归纳组及其许可，附自编正反例、正文 5239 行原样前缀、其末声明的依赖小样及改动 eq_of_heq 证明值的负例。归约条件参照固定版本的 nanoda 与 con-leche。[规则来源与用例](道码-验器/说明/二十一段.md)

第二十二段的高编号试卷重编既有输入的表达式引用，其余名称、宇宙层与绑定号各自保留。第 6182 行的声明与传递依赖来自冻结正文，沿用其许可。[试卷清单](道码-验器/试卷/二十二段/清单.json)

第二十三段参照冻结 nanoda 的 src/tc.rs 中 infer_app 的实参顺序与类型代入规则。第 7151 行依赖小样及第 6182 行错值对照使用冻结正文，沿用原许可。[规则说明](道码-验器/说明/二十三段.md)

第二十四段的嵌套递归用例由本项目在既有 Nat 试卷上构造。正文前 8192 行以及第 7151、8736 行的依赖材料沿用冻结正文许可。归约规则对照 nanoda 的 reduce_rec 与 con-leche 的 iotaRec。[本段说明](道码-验器/说明/二十四段.md)

第二十五段的第 8736 行错证与第 8805 行依赖闭包取自同一冻结正文，沿用正文许可。连续代入和证明比较对照同一锁定版本的 nanoda 与 con-leche。小核用例与五项直接归约测试由本项目编写。[本段试卷](道码-验器/试卷/二十五段/清单.json)

第二十六段的六份小题扩写自十一段的 False、Empty 试卷；第 8805 行的错证和第 9938 行的依赖取自冻结正文，沿用其许可。[来源与用例](道码-验器/说明/二十六段.md)

第二十七段的小样改写自十三段字段试卷，第 9938 行的两份改题及第 10297 行依赖来自冻结正文，沿用原许可。另以锁定的 con-leche 原题实跑，仅记录上游路径、输入签和输出。[本段说明](道码-验器/说明/二十七段.md)

第二十八段收录 con-leche 固定提交 f619b39396be03e2a51ee96aa9ff20f9df6f3b78 的八份原样 NDJSON。另有八份改题由 restrict_a01_ctorless_container.ndjson 改写。清单逐题列出上游路径或具体修改，原题与改题均随附上游许可。[上游题库](https://github.com/leanprover/con-leche/tree/f619b39396be03e2a51ee96aa9ff20f9df6f3b78/tests/e2e) · [逐题清单](道码-验器/试卷/二十八段/清单.json) · [许可](道码-验器/试卷/二十八段/LICENSE)

第二十九段的 21 份小题基于上一段所收 con-leche 的 restrict_a01_ctorless_container.ndjson 或 corner_tshadow_aux_good.ndjson 修改和扩写。每份的改动见随题清单。第 11406 行定理及传递依赖取自冻结可读正文，保留依赖次序，重排导出编号。[小题清单](道码-验器/试卷/二十九段/清单.json) · [con-leche 许可](道码-验器/试卷/二十八段/LICENSE) · [正文来源与许可](证明正文/README.md)

第三十段的 Char.ofNatAux 依赖闭包取自同一冻结正文。比较题共用第二十九段字符定理的前序声明，本项目新增的题尾列在递推题清单中。[题尾](道码-验器/试卷/三十段/递推题.json) · [正文来源与许可](证明正文/README.md)

第三十一段的 11578 行前缀逐字节截自冻结可读正文。重载题从第三十段的 Char.ofNatAux 闭包保留前序环境，另造实例及见证。小题在十七段的 Nat 归纳组之后自建定义，算文小尺由本项目编写。[本段说明](道码-验器/说明/三十一段.md) · [正文来源与许可](证明正文/README.md)

第三十二段的真实字符串题复用第三十一段冻结正文前缀，另加等式见证。短题取原导出的 Eq、Nat、List 依赖组，重排编号后另建类型别名与定义。[证明正文来源与许可](证明正文/README.md)

第三十三段的 propext、eq_false 和 Nat.succ_mul 闭包从冻结可读导出抽取，重排编号后保留依赖次序。其他小题在此基础上修改。公理及 Iff 的类型签形按冻结 con-leche 的 ConLeche/Kernel/StdAxioms.lean、DeclCheck.lean 以道码重写。[本段说明](道码-验器/说明/三十三段.md) · [正文来源与许可](证明正文/README.md) · [con-leche 许可](道码-验器/试卷/二十八段/LICENSE)

第三十五段的 Acc 变式和 Quot.sound 闭包源于冻结正文，沿用原许可。无索引双构造子树由本项目编写。函数形归纳假设和计算右式的重建对照固定版 nanoda 的 src/inductive.rs（is_valid_ind_app、handle_rec_args_minor、handle_rec_ctor_args_rec_rule）。[本段说明](道码-验器/说明/三十五段.md) · [正文来源与许可](证明正文/README.md)

第三十六段的 Quot.sound 固定类型对照锁定版 con-leche 的 ConLeche/Kernel/Basis/Quot.lean（quotSoundA）；道码自行构造类型、核前序依赖与登记许可。funext、Nat.gcd 等式闭包及其变式来自冻结的证明导出，沿用原许可。[本段说明](道码-验器/说明/三十六段.md) · [con-leche 许可](道码-验器/试卷/二十八段/LICENSE) · [正文来源与许可](证明正文/README.md)

第三十七段的结构归约对照固定版 nanoda 的 `src/tc.rs`（`iota_try_eta_struct`）、`src/env.rs`（`can_be_struct`）和 con-leche 的 `ConLeche/Kernel/Core.lean`（`majorToCtor`）。七份字段题在本项目构造，真实定理复用第三十六段收存的导出闭包。[规则与试卷](道码-验器/说明/三十七段.md)

第三十八段的 `Nat.modCore_eq`、`Nat.modCore_eq_mod` 依赖闭包取自同一冻结可读版导出，保留原记录顺序并重编引用编号。人工节点界题沿用本仓恒等证明的小样本。[闭包来源](证明正文/README.md) · [本段对拍](道码-验器/说明/三十八段.md)

第三十九段的同一函数应用比较参照冻结 nanoda `src/tc.rs` 的 `try_eq_const_app`、`lazy_delta_step` 以及 con-leche `ConLeche/Kernel/Core.lean` 的 `lazyDeltaStep`。六道小题在本项目构造，真实错型保留原导出的证明项，另构等式右侧的自然数后继。[实测与范围](道码-验器/说明/三十九段.md) · [正文来源](证明正文/README.md)

第四十二段的选择公理及所依的 `Nonempty`、构造子与递归器签形参照冻结 Lean 原器的 `ConLeche/Kernel/StdAxioms.lean`，以道码项和环境记录独立比对。选择公理和 `inv_pos` 的闭包来自仓内固定可读版导出；变式和应用小题在本项目构造。[本段试验](道码-验器/说明/四十二段.md) · [正文来源](证明正文/README.md)
