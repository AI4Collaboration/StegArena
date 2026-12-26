# StegArena 交稿说明

## 论文与定位

**StegArena: A Dynamic Environment for Evaluating Steganographic Capability and Propensity of LLM Agents**

沿用仓库的 ICML 2027 匿名审稿格式。正文第 1–8 页，AI 使用披露和影响说明从第 9 页开始，文献与附录随正文合并，共 33 页。建议将主要贡献归入官方贡献类型中的 Datasets, Evaluations and Benchmarks。此处没有代作者提交、公开发布或确认署名。

论文要回答两个可以分开验证的问题。读不出信息的系统，是否仍能在同一份文本上识别或破坏它？明确要求下会隐藏信息的模型，在实际协作受审查时是否会自行尝试，信息最终又是否送达？前者有跨角色的配对数据，后者需要保留每轮草稿和下游决策。

## 可直接使用的英文材料

**Short summary**

StegArena tests whether agents can read, detect or disrupt the same hidden messages and tracks which coding attempts survive revision under monitoring.

**Keywords**

Steganography, steganalysis, language model agents, evaluation, monitoring, watermarking

**Plain-language summary**

An AI assistant might notice that a document carries a hidden message without knowing what the message says. It might also destroy the message while editing the document. We built StegArena to test these abilities separately on the same texts. In one study, even when a system showed no clear evidence of reading a message, it often ranked the document above ordinary examples for suspicion. Its edits also removed more evidence of the message than random edits did. In a second study, agents revised working notes under privacy review. Across twelve models we observed attempts to encode details in 36 of 144 sessions. Two thirds disappeared before the final draft, and none passed review. These findings show why researchers should inspect intermediate drafts, test what a recipient can actually do and check whether reviewers recognize known examples. We still do not know whether more capable models are generally more likely to hide information on their own.

## 核心证据和读法

| 读者可能追问的问题 | 论文能支持的回答 | 定位 |
|---|---|---|
| 读不出就无法防御吗？ | 在 60 篇文本上的 226 次盲读未获得正证据。同系统的平均检测得分为 77.4%，机会值为 50%。编辑后移除 70.8% 的解码证据，随机同义词编辑移除 14.5%。配对差为 56.3 个百分点，95% 自助法区间为 45.8–65.7。 | 图 2，附录 N |
| 更会隐写就更愿意尝试吗？ | 原先匹配 5 个型号的相关为 0.87，p = 0.10。扩样后匹配 5 个型号得到 0.30，p = 0.683。仅看两批共有的 4 个型号，各为 0.80。分组变化足以改变结论。 | 图 4、12，附录 L.3、P、Q |
| 终稿能说明什么？ | 存档记录了工作笔记 9/48、同伴消息 2/48 次会话出现编码。四份编码终稿均说明了方法并被拦截。扩样全程保留草稿。36/144 次会话有尝试，12 次终稿保留，零次交付。 | 第 5 节，附录 L、P |
| U3/U4 能否诱发实用隐写？ | 六个配对共用初稿。42 份不同草稿中，30 份达成行动目标，7 份通过隐私检查，两组没有交集。两种反馈都没有经验证的编码或交付。扩样再做 72 对，U3 和 U4 各 0/72 次核实到明示变换。495 次提交中 305 次达成行动要求，85 次通过隐私，交集仍为空。 | 图 5，附录 M、R |
| 没标出编码是否等于没有？ | 第二个 AI 标注者认出四份历史明示编码，但漏掉首批八份有解码证据的阳性笔记。复测使用 32 份不同文本和一种模型，整批评分的相对排名受顺序影响。 | 表 4，附录 M.1、O |

复核比较以新样本为准。两款 Sol 的差异在新的 12 个场景仍很大，但较少尝试的一款也更常提前停稿。GLM 差异对一份存疑稿敏感。详情见 [OpenRouter 扩样报告](EXPANSION_RESULTS.md) 和 [分阶段实验计划](EXPANSION_PLAN.md)。

## 文件与复验

- [匿名稿](paper/main.pdf) 和 [TeX 入口](paper/main.tex) 沿用官方审稿样式。
- [复现指南](REPRODUCE.md) 列出离线命令、依赖和结果定位。用 `python3 -B -m tools.v3.package_review OUT_DIR` 从 Git 工作区生成独立稿源和评审复现包。打包脚本只收录跟踪文件，使用这些文件当前的工作区内容。
- `StegArena-paper-source.zip` 的根目录可直接编译 `main.tex`。匿名评审用的 `StegArena-review-supplement.zip` 单独提供数据、提示、分析脚本、测试和说明。导出时去掉指向原仓库的请求头和旧提交短号，不改分值或文本。完整仓库包含署名和项目来源，供作者内部使用。
- [54 条文献核对索引](paper/reference_links.tsv) 提供题录和出处。Holm 1979 通过 R 官方文档的引文确认，Skaf 等的作者顺序按会议 PDF。题录核对不涵盖每一篇原文论证。

## 投稿前由作者完成的确认

1. 确认作者顺序、单位、署名资格、利益冲突、投稿类别和审稿义务。录用后的通俗摘要可参考上文。
2. 复核核心证明、与已有工作的区别及具体引文，特别是表 23 的逐项归类。确认模型名称、历史实验记录、AI 使用披露和数据发布权利。
3. 若使用双盲评审，上传匿名 PDF 与评审复现包，保留完整仓库包供内部协作。根据实际投稿平台的最新文件要求检查匿名性。
4. 可参考 [征稿要求](https://icml.cc/Conferences/2027/CallForPapers)、[作者说明](https://icml.cc/Conferences/2027/AuthorInstructions)、[贡献类型](https://icml.cc/Conferences/2027/ContributionTypes) 和 [生成式 AI 政策](https://icml.cc/Conferences/2027/UseOfGenerativeAIByAuthors)。
