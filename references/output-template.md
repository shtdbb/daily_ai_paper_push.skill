# Output Template

Use Chinese. Keep each entry dense and useful for AI/large-model algorithm readers.

## Header

```markdown
**AI/大模型新论文与技术工作日报 (T-1: YYYY-MM-DD)**

筛选范围：papers.cool、Hugging Face Daily Papers、arXiv/项目页/官方博客/X/Reddit/微信公众号等；只保留通过质量筛选的论文、技术工作和高信号话题。
```

## Local HTML Artifact

After the Markdown digest is final, render a same-name local HTML page with `scripts/render_digest_html.py`. Use the Markdown file as the primary deliverable and the HTML file for browser reading.

## Entry Template

```markdown
1. **<Title>**

* **来源：** <papers.cool/HF/arXiv/blog/social/微信公众号 link>, arXiv <id>, <分区/会议/博客/平台>
* **作者/机构：** <作者、社交作者或机构背景；说明来源是 arXiv 元数据、HF organization、项目页、X author profile、Reddit post metadata 等；能确认会议/期刊/投稿状态则写明，不能确认则写“暂未看到明确会议/期刊信息”。>
* **动机：** <一句话说明要解决的问题。>
* **文章发现：** ① <发现1>；② <发现2>；③ <发现3>。
* **方法：** <用具体机制说明方法，不要只复述论文标题。>
* **结果：** <关键实验、对比对象、数据集、收益，能给数字就给数字。>
* **评价：** <判断为什么值得读、适用场景、局限或风险。>
* **额外信息：** <相关工作/审稿状态/代码项目/社交讨论/不确定性。>
```

## Style Rules

- This template is optimized for local file reading and later custom push. Do not use Markdown heading markers such as `#`, `##`, or deeper heading levels in the message body.
- Use numbered bold titles for entries, e.g. `1. **Paper Title**`.
- Use second-level bullet fields below each entry with `*`.
- If a bold label ends with punctuation such as `:`, add one space after the closing `**`, e.g. `**方法：** <content>`.
- If a paper has no clear diagnostic findings, omit `文章发现` rather than inventing one.
- Do not merge work authors with social-post authors unless the source proves that they are the same person or organization.
- If a Reddit/X/WeChat post is included as a topic rather than a paper, keep `来源` as the post/article and use `作者/机构` for the poster/account context; put verification limitations in `额外信息`.
- Avoid "提出了一个框架" as the main explanation; describe the actual mechanism.
- In technical descriptions, prefer Chinese terminology with the English original in parentheses on first mention, e.g. `上下文管理器 (context manager)`, `测试时扩展 (test-time scaling)`, `模型路由 (model routing)`, `奖励扰动 (rewarded perturbation)`, `过程监督 (process supervision)`, `稀疏自编码器 (sparse autoencoder)`, and `检索增强生成 (retrieval-augmented generation)`.
- Do not force Chinese translations for consensus terms whose English form is clearer for the target audience. Keep terms such as `LLM`, `token`, `prompt`, `agent`, `arXiv`, `benchmark`, `LoRA`, `MoE`, `RAG`, `CoT`, `RLHF`, `GRPO`, model names, framework names, and dataset names as-is unless the original paper uses a clear Chinese name.
- After first mention, use the shorter Chinese term or the standard abbreviation consistently, for example `上下文管理器` or `context manager`, but avoid repeatedly writing the bilingual pair in the same entry.
- Do not use "显著提升" without numbers or a concrete comparison.
- State uncertainty plainly: "尚未看到代码", "只看到项目页未看到论文", "社交讨论未独立复现".
- Keep most entries around 180-350 Chinese characters, but allow longer entries for truly important work.
- Add a short bold `**未展开但可关注**` block only when there are borderline items worth tracking.
