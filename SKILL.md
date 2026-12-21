---
name: daily-ai-paper-push
description: "Produce a Chinese daily T-1 digest for AI/large-model algorithm readers, covering high-quality AI/大模型 (large-model), 多模态 (multimodal), AIGC 论文、技术报告、工程博客、可信社交线索和高信号微信公众号文章, while excluding benchmark-centered work, video-generation work, and embodied/robotics work. Use when the user asks for 每日新论文推送、T-1 论文、AI 论文精选、大模型论文日报、AIGC 论文日报、Hugging Face Daily Papers or papers.cool based research screening, or to maintain/iterate the daily paper-push workflow."
type: workflow
lifecycle: active
---

# Daily AI Paper Push

Create a concise Chinese daily digest for AI/large-model algorithm audiences. Default to target date = local yesterday (T-1), covering new work available up to that date, not today's same-day feed.

## Quick Start

1. Collect paper/work/topic candidates with `scripts/collect_candidates.py`.
2. Read `references/sourcebook.md` only when deciding which sources to query or extend.
3. Read `references/quality-rubric.md` before final filtering.
4. Read source materials for finalists: LaTeX source first for arXiv work, then HTML/PDF/project/blog text when source is unavailable.
5. Write the digest Markdown using `references/output-template.md`.
6. Render the Markdown to a readable standalone HTML page with `scripts/render_digest_html.py`.
7. After user feedback or a clear selection mistake, update the rubric/sourcebook rather than only fixing the one report.

The primary deliverable is the Markdown file (and matching HTML). No automatic push to any messaging platform is performed; the user will handle custom distribution later.

## Candidate Collection

Run from any workspace:

```bash
python3 /path/to/skills/daily-ai-paper-push/scripts/collect_candidates.py \
  --date YYYY-MM-DD \
  --out /tmp/daily-ai-paper-candidates.json
```

If no date is provided, the script uses local yesterday as the cutoff date. It collects:

- `papers.cool` arXiv AI-adjacent categories with `date=...&sort=1`.
- arXiv API `submittedDate` results for the same AI-adjacent categories. Treat this as the near-equivalent fallback for `papers.cool` when category pages are inaccessible, and as a primary completeness check even when `papers.cool` works.
- Hugging Face Daily Papers from `/api/daily_papers?date=...`; by default this uses cutoff date + 1 day, because the morning T-1 digest on 2026-05-20 should check the HF page dated 2026-05-20 while papers.cool checks arXiv date 2026-05-19. Override with `--hf-date` when needed.
- Hugging Face Daily Papers HTML date-page fallback when the JSON API fails or returns no candidates; enrich those candidates through arXiv before final use.
- Reddit top-day posts from high-signal AI/model communities such as `r/MachineLearning`, `r/LocalLLaMA`, `r/OpenAI`, and `r/StableDiffusion`. These enter the same sorted candidate pool as weak social leads or standalone hot topics.
- PullPush keyword archive search for Reddit topics such as DeepSeek, Qwen, LLM evals, reproduction notes, inference, and arXiv links. Use this when direct Reddit is blocked or too sparse.
- X/Twitter recent-search posts when `X_BEARER_TOKEN` or `TWITTER_BEARER_TOKEN` is available. Without a token, the script records the X source as unconfigured and continues.
- Public third-party fallbacks when official social access is unavailable: PullPush archive snapshots for Reddit, and filtered search snapshots for public X/Twitter status URLs. These fallbacks try target date first and then older windows up to T-2 by default. Treat them as weaker than direct platform or author/company evidence.
- WeChat official-account article search via Sogou Weixin, with Bing public `mp.weixin.qq.com` snapshots as fallback. Use this for Chinese technical articles, reports, industry digests, and links to primary work.
- Official organization RSS/Atom feeds for OpenAI, Hugging Face Blog, Google AI/Research blogs, Apple ML Research, PyTorch, Databricks, Together AI, and NVIDIA Developer Blog.
- Hacker News Algolia no-auth search as a weak but stable attention-signal source for fresh papers, releases, and engineering posts; verify linked artifacts before selecting.
- Hugging Face community posts and Hugging Face model activity as real-time signals for model releases, demos, quantizations, replications, and implementation notes. Treat model-activity hits as leads until the model card, paper, or code is verified.
- Curated GitHub issue/PR search in vLLM, SGLang, llama.cpp, Transformers, TensorRT-LLM, FlashInfer, lm-evaluation-harness, Axolotl, and Unsloth for reproduction, benchmark, regression, performance, and deployment discussions.
- Juejin search for Chinese implementation notes and technical discussions around LLMs, DeepSeek/Qwen, inference, and reproductions. Verify article quality and linked artifacts before selecting.
- arXiv abstract-page metadata enrichment for deduped arXiv candidates, including authors, subject/comment fields, DOI, and any visible journal/conference/status hints.

Use the script output as a candidate pool, not as the final answer. Likes, stars, and upvotes are weak signals and must be overridden by paper quality.

## Screening Workflow

1. Deduplicate by arXiv id first, then normalized title.
2. Keep a broad first pass across LLM reasoning/training/inference, multimodal/VLM, image/audio generation, non-embodied agents/tool use, alignment/safety/eval methods, systems for large models, and strong industrial technical reports.
3. Hard-exclude benchmark-centered work, video-generation work, and embodied/robotics work even when they are popular on Hugging Face, social platforms, or WeChat.
4. Reject obviously low-value items early: vague framework papers without experiments, incremental benchmark variants without actionable findings, unsupported product claims, pure marketing posts, or social posts without primary-source confirmation.
5. Verify each serious candidate through primary or near-primary evidence: arXiv/OpenReview/venue page, project page, GitHub, company engineering/research blog, author post, conference acceptance page, Google Scholar/Semantic Scholar/Papers With Code when useful.
6. For every finalist, record author background from the best available source: paper metadata, project/company page, author/company social account, or institution field from a reliable API. Also search for venue/submission status; if only arXiv comments or no status is available, say so plainly.
7. Read finalists directly. For arXiv ids, try:

```bash
python3 /path/to/skills/daily-ai-paper-push/scripts/fetch_arxiv_artifact.py 2605.xxxxx \
  --out-dir /tmp/daily-ai-paper-artifacts
```

Prefer extracted LaTeX/source text. If unavailable or incomplete, read arXiv HTML/PDF and the project/blog pages.

## Final Selection

Default to 5-8 entries. Fewer is acceptable when the day is weak. Do not pad the digest with mediocre items.

Each selected item must have at least one clear reason to matter:

- a genuinely useful method or training/evaluation recipe;
- strong empirical result with credible baselines;
- a systems/efficiency result likely to affect deployment;
- a major industrial release or technical report with reproducible details;
- a social/blog finding confirmed by primary evidence and practically useful.

## Output Rules

Write in Chinese. Keep the tone analytical, not promotional. For each entry, include:

- title;
- source line: original source(s), arXiv id if any, category/venue/blog/platform;
- one-line author/person or institution/company context when discoverable, with source attribution such as `arXiv metadata`, `HF organization field`, `project page`, `X author profile`, or `Reddit post metadata`;
- venue/submission status when discoverable; if only arXiv/category information is visible, do not invent a conference;
- `动机`;
- `文章发现` when the paper has explicit observations/diagnostics;
- `方法`;
- `结果`;
- `评价`;
- `额外信息` when there is related work, OpenReview/venue status, code/project caveat, social discussion, or uncertainty.

When explaining technical content, prefer Chinese terms followed by the English original in parentheses on first mention, such as `上下文管理器 (context manager)`, `测试时扩展 (test-time scaling)`, `奖励扰动 (rewarded perturbation)`, and `过程监督 (process supervision)`. Keep consensus terms un-translated when Chinese wording would be awkward or less precise, especially `LLM`, `token`, `prompt`, `agent`, `arXiv`, `benchmark`, and common model/framework names.

Use `references/output-template.md` for exact formatting.

After writing the local Markdown digest, always create a matching HTML page in the same output directory so it can be opened directly in a browser:

```bash
python3 /path/to/skills/daily-ai-paper-push/scripts/render_digest_html.py \
  /absolute/path/daily_ai_papers_T-1_YYYY-MM-DD.md
```

The default HTML path is the Markdown path with `.html` suffix, for example `daily_ai_papers_T-1_YYYY-MM-DD.html`. The Markdown is the primary deliverable; the HTML is the local reading artifact. In the completion note, include both paths and the selected-entry count.

## Iteration

Treat every run as feedback for the skill:

- If a selected item later proves weak, add the failure mode to `references/quality-rubric.md`.
- If a source repeatedly yields strong work, add it to `references/sourcebook.md`.
- If the user prefers a different depth, count, domain balance, or writing style, update `references/output-template.md` or this workflow.
- Keep changes narrow and validate the skill with `quick_validate.py` after edits.
