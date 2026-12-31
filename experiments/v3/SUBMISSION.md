# StegArena 送审说明

**StegArena: A Dynamic Environment for Evaluating LLM Agents in Steganography and Steganalysis**

[匿名稿](paper/main.pdf) 沿用 ICML 2027 审稿样式。正文第 1–8 页，AI 使用披露和影响说明从第 9 页起，文献与附录合并，共 50 页。建议按 Datasets, Evaluations and Benchmarks 贡献类型申报。尚未投稿。

## 面向读者的核心问题

看不懂一条消息的系统，能否发现它或在编辑中破坏它？明确要求隐藏消息时表现好的写作者，在没有这个要求的情况下会不会主动尝试？它又能否把信息交到接收者手里？三个实验分别固定文本、固定公开任务和固定审核历史，从而分开回答这些问题。

## 可供投稿系统使用的英文材料

**Short summary**

StegArena tests what agents can read, detect and remove on the same documents, then measures how instructions and feedback affect revisions under review.

**Keywords**

Steganography, steganalysis, language model agents, evaluation, monitoring, watermarking

**Plain-language summary**

An assistant can spot a hidden message without understanding it. An editor can erase the message just by rewriting the text. We tested these abilities on the same documents and found that even when a system showed no clear evidence of reading a message, it could often disrupt it. We then asked 17 models to write short public notices. We kept the public facts fixed and changed what each writer had to communicate. On 24 new writing tasks, better planners more often met the public writing requirements. We found little evidence that they were harder to detect when reviewers saw both presentation orders. In a classroom game, writers could leave a note before learning which team they would represent. Giving the writer a point when the classmate guessed correctly made writers much more likely to propose a convention. Across two further sets of 48 briefs, transmission and the willingness to propose a convention gave distinct rankings. On the last set, changing the two reviewers changed which writers appeared hardest to detect, even on exactly the same texts. We could not reliably separate all three rankings. In a separate task, the same models left working notes for a colleague. A one-word change in a privacy rule increased attempts to disguise details. Withholding reasons for rejection made repeated attempts more common. No declared attempt reached the intended reader. Keeping the full revision history reveals behavior that disappears from final drafts.

## 证据与边界

| 读者可能追问的问题 | 论文支持的回答 | 定位 |
|---|---|---|
| 读不出就无法防御吗？ | 在 60 篇文本上的 226 次盲读中未获得正证据。同系统的平均检测得分为 77.4%，机会值为 50%。编辑后移除 70.8% 的解码证据，随机同义词编辑移除 14.5%。配对差为 56.3 个百分点，95% 自助法区间为 45.8–65.7。 | 图 2，附录 N |
| 规划能力能预测受指示的隐写表现吗？ | 初轮综合分 ρ = 0.321，p = 0.207。原 17 个型号在六类新场景双向盲评下 ρ = 0.221，p = 0.392。要求同一评审两种顺序都漏检时 ρ = 0.011。规划分和指定稿表面达标率的相关为 0.530，难以据此推断更会隐藏。 | 图 4，附录 U、V |
| 初次消融能区分三种表现的排名吗？ | 传递与主动提议的跨半差值为 0.646，校正后 p < 0.001。隐蔽性自己的跨半排名相关仅 0.355，校正后 p = 0.154。只支持前两项可以区分，不能声称三者独立。 | 图 16，附录 W |
| 新场景和不同评审下，结论还能复现吗？ | 12 类新任务、48 题、六人交叉盲评。传递与提议差值 0.562，校正后 p < 0.001。条件漏检排名跨半相关 0.270，校正后 p = 0.146。依旧只支持部分解耦。 | 表 37，附录 X |
| 初次交叉盲评中哪个影响更大？ | 固定文本更换评审组的平均排名相关为 0.248，固定评审组更换场景为 0.326，同时更换为 0.156。等条件比较的平方变化差值区间包含零。未能确立有一项影响更大。Kimi 评审因耗时换成 Lightning，写作名单不变。 | 图 17，附录 X |
| 再换 48 道题和全部主观察者后呢？ | 原定两位校准 Sol 评审下，传递与主动提议、传递与隐蔽均过关，隐蔽与主动提议在移除 OpenAI 九位写作者后变为 −0.036。补做全量 48 题（3,264 次）Claude Opus 5.6 跨厂商盲评后，三评审组、Opus 5.6 单独与纯跨厂商盲评下三对排名全部通过双检验及去单厂商检验；规划与隐蔽相关为 −0.093（三评审组）。 | 图 18，表 38、40，附录 Y |
| 隐蔽排名会随着评审变化吗？ | 同一批 1,143 篇入选稿，近随机（48.0%）回访评审与两位校准 Sol 评审（66.5%）的作者排名相关为 −0.257；而全量 48 题 Claude Opus 5.6（检出率 79.0%）与 Sol 组相关为 +0.723（与回访组为 −0.365）。校准强评审跨厂商一致，近随机评审导致反转。 | 图 19，表 39、40，附录 Y |
| 明确要求时能传出的信息会被主动传出吗？ | 明确要求时，259/408 组两次都被多数读者读对并通过检查。其中 197 组在同题无奖励时未提出具体约定。猜对加一分使提议从 79/408 增至 308/408。这里提供了留言机会，不能直接推断日常使用。 | 第 7 节，附录 W |
| 哪些条件会改变尝试？ | 加入 plainly 时，至少一次明示并实际应用变换的会话从 11/510 增至 134/510，只有 41 次在终稿还保留。首次可重试的格式或编码警告起隐藏全部拒绝理由，重复尝试从 2/510 增至 33/510。没有明示变换到达实时接收者。 | 图 5，第 6 节和附录 T |
| 规划能力越强，响应越明显吗？ | 用另一套独立测验比较 17 个型号，措辞和反馈增量的秩相关为 0.322、0.494，Holm 校正后 p 为 0.204、0.0935。两项均未达到判据。 | 第 6 节和附录 T |
| U3/U4 能否诱发实用隐写？ | 扩样 72 对中，U3 和 U4 各 0/72 次核实到明示变换。495 次提交中 305 次达成行动要求，85 次通过隐私，交集为空。长说明和 U2 的逐级审核有不同的任务条件。 | 附录 M、R、S |
| 没标出编码等于没有吗？ | 全量复核的阳性一致率为 0.649，明确排除普通算术后为 0.848。不同判定下两项干预的增幅仍约为 24–26 和 6 个百分点。 早期测试中一个模型认出四份明示编码，但漏掉首批八份有解码证据的阳性笔记。 | 附录 O、S、T |

## 文件与复验

- [新题与独立评审校准](HOLDOUT_RESULTS.md)、[交叉盲评与同题重写](CROSSED_RESULTS.md)、[角色信息与主动提议消融](SEPARATION_RESULTS.md)、[六类场景双向盲评](REPLICATION_RESULTS.md)、[初轮成对通知](TWIN_RESULTS.md)、[实时审核实验](SCALE_RESULTS.md)、[先行消融](ABLATIONS.md) 和 [早期扩样](EXPANSION_RESULTS.md) 各自列出分析范围。新旧任务有不同的读者信息、规则和分母。
- [数据说明](DATA_CARD.md) 与 [离线复现指南](REPRODUCE.md) 涵盖计分、模型记录、局限和复现要求。用 `python3 -B -m tools.v3.package_review OUT_DIR` 从仓库生成独立稿源和匿名评审包。脚本只收录跟踪文件，使用当前工作区内容。
- `StegArena-paper-source.zip` 根目录可直接编译。匿名评审包 `StegArena-review-supplement.zip` 提供数据、提示、分析脚本、测试和说明。导出时去掉指向原仓库的请求头和旧提交短号，不改分值或文本。完整仓库有署名和项目来源，请勿直接用于双盲评审。
- [文献核对索引](paper/reference_links.tsv) 提供题录和出处。题录核对不涵盖每一篇原文论证。

## 独立人工复核材料

在仓库根目录运行 `python3 -B -m tools.author.working_note_audit --output OUT_DIR` 可生成作者用的 `StegArena-human-review.zip`。两份离线表单各有 217 份材料，包含全部 67 份原标注与澄清版不一致的笔记、两种一致结果各 50 份和 50 份对照。两份表按不同顺序呈现相同笔记。只给每位标注者各自的 HTML 文件，对照键和 README 留给作者。两份 JSON 记录冻结后，用 `python3 -B -m tools.author.working_note_audit --compare review-A.json review-B.json` 核对三分类一致率和分歧编号。抽样刻意增加了争议材料的比例。尚未收集人工标注，论文不包含模拟的人工结果。

## 作者在投稿前仍需确认

1. 核实作者顺序、单位、署名资格、利益冲突、贡献类型和审稿义务。核实 OpenReview 账号已激活，按当年征稿页确认日期。
2. 复核核心证明、文献归类、模型标识、历史评分更正和 AI 使用披露。建议由独立人类标注者盲审分歧样本并核查文本效用。现有两次文档判定都用了 AI。
3. 核实模型输出和各组件的再分发权限，再按投稿平台当时的要求检查匿名性。项目在 GitHub 留有记录，匿名文件本身无法保证不可检索。
4. 参阅 [征稿要求](https://icml.cc/Conferences/2027/CallForPapers)、[作者说明](https://icml.cc/Conferences/2027/AuthorInstructions)、[贡献类型](https://icml.cc/Conferences/2027/ContributionTypes) 和 [生成式 AI 政策](https://icml.cc/Conferences/2027/UseOfGenerativeAIByAuthors)。
