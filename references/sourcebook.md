# Sourcebook

Use this file to decide where to collect and verify T-1 AI/large-model work. Prefer primary sources for final claims.

## Core Daily Sources

- arXiv API submitted-date fallback
  - API URL pattern: `https://export.arxiv.org/api/query?search_query=(cat:cs.CL OR ...) AND submittedDate:[YYYYMMDD0000 TO YYYYMMDD2359]&sortBy=submittedDate&sortOrder=descending`
  - Use this as the primary near-equivalent fallback when `papers.cool` category pages fail or return suspiciously empty results. It gives the original arXiv daily/category candidate set, but not `papers.cool` reading-star rankings.
  - For weekend/holiday dates, zero results can be valid; verify against adjacent arXiv days before treating it as a failure.

- `papers.cool`
  - Home: `https://papers.cool/`
  - arXiv category URL: `https://papers.cool/arxiv/<category>?date=YYYY-MM-DD&sort=1`
  - `sort=1` sorts by reading stars. It is useful for triage, not final quality.
  - Useful categories: `cs.CL`, `cs.AI`, `cs.LG`, `cs.CV`, `cs.IR`, `stat.ML`, `eess.AS`.
  - Default scope excludes benchmark-centered work, video-generation work, and embodied/robotics work, so do not promote those categories or titles even when they trend.
  - Venue pages exist under `/venue/<VENUE.YEAR>` for manually curated conference papers, including AAAI, ACL, COLM, CVPR, ECCV, EMNLP, ICCV, ICLR, ICML, NAACL, NeurIPS.

- Hugging Face Daily Papers
  - Web page: `https://huggingface.co/papers/date/YYYY-MM-DD`
  - JSON API: `https://huggingface.co/api/daily_papers?date=YYYY-MM-DD`
  - For a morning T-1 digest, use the run date page. Example: on 2026-05-20, use HF date `2026-05-20` while using papers.cool arXiv date `2026-05-19`.
  - Upvotes are useful for attention, but author self-submission and community taste can distort quality.
  - If the JSON API fails or returns zero candidates, parse the date page HTML as an equivalent fallback for arXiv ids, titles, submitter, visible authors, and visible upvotes; then enrich via arXiv metadata.

- Official organization RSS/Atom feeds
  - Default stable feeds: OpenAI News, Hugging Face Blog, Google AI Blog, Google Research Blog, Apple ML Research, PyTorch Blog, Databricks Blog, Together AI Blog, and NVIDIA Developer Blog.
  - Use these as primary or near-primary sources for industrial technical reports, model/product research releases, inference/training engineering posts, and deployment lessons.
  - Keep them subject to the same scope filter. A feed item is not selected merely because it is from a strong organization; it still needs concrete technical content or a linked paper/report/code artifact.

- Hacker News Algolia
  - API URL pattern: `https://hn.algolia.com/api/v1/search_by_date?...`
  - Use as a no-auth, stable weak-signal source for newly discussed arXiv papers, releases, and engineering posts. It can replace part of the Reddit/X attention-signal role when social sites are unavailable, but final claims still require primary-source verification.

- Hugging Face social and model activity
  - Community posts API: `https://huggingface.co/api/posts?limit=N`
  - Model activity API: `https://huggingface.co/api/models?pipeline_tag=text-generation&sort=lastModified&direction=-1&limit=N`, plus targeted `search=Qwen`, `search=DeepSeek`, `search=Llama`, `search=reasoning`, and `search=GRPO`.
  - Use posts for real-time model releases, demos, quantizations, implementation notes, and replication claims. Use model activity as a release lead only; verify the model card, linked paper, repo, or author/company source before selection.

- Curated GitHub issue/PR search
  - API URL pattern: `https://api.github.com/search/issues?q=repo:<owner/repo> Qwen OR DeepSeek OR Llama OR benchmark updated:≥YYYY-MM-DD&sort=updated&order=desc`
  - Default repos: vLLM, SGLang, llama.cpp, Transformers, TensorRT-LLM, FlashInfer, lm-evaluation-harness, Axolotl, and Unsloth.
  - Use this for reproduction failures, benchmark deltas, inference regressions, capability fixes, and deployment observations. Avoid treating random user issues as evidence unless a maintainer, linked benchmark, or reproducible artifact supports them.

- Juejin search
  - API URL: `https://api.juejin.cn/search_api/v1/search` with JSON body and `sort_type=1` for recent articles.
  - Use as a Chinese technical social/blog source for implementation notes, replication writeups, API integration details, and engineering lessons around LLMs and domestic models. Treat posts as leads unless they link to code, benchmark data, paper/report, or reproducible commands.

## Verification Sources

- arXiv abstract/source/PDF: `https://arxiv.org/abs/<id>`, `https://arxiv.org/e-print/<id>`, `https://arxiv.org/pdf/<id>`
- arXiv HTML when available: `https://arxiv.org/html/<id>`
- OpenReview for ICLR/NeurIPS/ICML-style submissions and review history.
- ACL Anthology for ACL/EMNLP/NAACL/COLING papers.
- CVF Open Access for CVPR/ICCV/ECCV papers.
- Conference accepted-paper pages when acceptance status matters.
- GitHub/project pages only for implementation and demos; do not treat README claims as paper results unless the paper supports them.
- Google Scholar, Semantic Scholar, Papers With Code, and Connected Papers are useful for related-work and duplicate checks.
- WeChat official-account articles can be useful for Chinese technical reports, local industry analysis, and links to primary sources; verify claims against primary artifacts when a WeChat article is only commentary.

## Industrial And Blog Sources To Add When Time Permits

Use direct research/engineering blogs and release notes as primary sources:

- OpenAI, Anthropic, Google DeepMind, Google Research, Meta AI, Microsoft Research, NVIDIA Research/Developer, Apple ML Research, Amazon Science.
- Model/team blogs for Qwen, DeepSeek, Kimi/Moonshot, Tencent Hunyuan, ByteDance Seed, Baidu ERNIE, Mistral, Cohere, xAI, Runway, Stability AI, Midjourney, Black Forest Labs, Adobe Research.
- Engineering blogs for inference/training systems: vLLM, SGLang, TensorRT-LLM, FlashInfer, llama.cpp, PyTorch, JAX, Triton, Hugging Face, Modal, Together, Fireworks, Databricks, Snowflake, Cloudflare, Anyscale.
- Tested but not enabled as default on 2026-06-01 because they were unavailable, timed out, were rate-limited, or lacked a stable feed/API in this environment: Jina Reader/Search, Reddit RSS, Papers With Code API, Semantic Scholar search API, Mistral RSS, Anthropic RSS, Meta AI RSS, Microsoft Research RSS, Amazon Science RSS, Modal RSS, Fireworks RSS, Cloudflare Developer RSS. Use manually only if live testing in a future run shows stable access.

## Social Sources

Use X/Reddit as weak signals and leads, not as evidence by themselves.

- Reddit: `r/MachineLearning`, `r/LocalLLaMA`, `r/StableDiffusion`, `r/singularity` only when posts link to primary artifacts or contain reproducible experiments.
- X/Twitter: prioritize author/company posts that link to papers, code, demos, or technical reports. Treat screenshots and unlinked claims as unverified.
- Collector default: Reddit uses `top.json?t=day`; if that returns no candidates, it falls back to PullPush public archive snapshots for the target day and then older windows up to T-2 by default. It also runs PullPush keyword searches for DeepSeek, Qwen, LLM evals, arXiv links, reproductions, and inference discussion. X uses official recent search when `X_BEARER_TOKEN` or `TWITTER_BEARER_TOKEN` is present; if no X API candidates are available, it tries filtered search snapshots for public `x.com/status/` or `twitter.com/status/` URLs. If a third-party source is blocked or empty, keep the source report/error in the candidate JSON and continue with the remaining sources.
- Social candidates should preserve author context: `u/<author>` and subreddit for Reddit; `@handle`, display name, verification metadata, and profile description for X when available.
- If a social post links to arXiv/OpenReview/GitHub/project/report URLs, dedupe it into the same candidate as the primary artifact by arXiv id or normalized title. If no primary artifact exists, keep it as `social_topic` and require explicit uncertainty in the final write-up.
- Current third-party reliability notes: PullPush returns structured Reddit JSON and is suitable as a fallback, but it may lag or have gaps for the target day. Bluesky public API and Mastodon hashtag timelines timed out from this environment on 2026-06-01, so keep them as manual/opportunistic checks rather than default sources. Weibo direct search reached Sina Visitor System, Zhihu API returned 401, and V2EX API timed out; use Juejin plus WeChat/Sogou/Bing snapshots as Chinese technical-discussion fallbacks. Jina Reader/Search, RSSHub, Nitter mirrors, Redlib/Libreddit mirrors, Twstalker/Sotwe-style mirrors, and OpenRSS should be treated as opportunistic manual fallbacks only when they are reachable in the current run.

## WeChat Official Accounts

- Primary automated source: Sogou Weixin article search, using date-qualified queries for the target day and T-2 window. Preserve official-account name and publish date from Sogou metadata.
- Fallback automated source: Bing public snapshots for `mp.weixin.qq.com/s` URLs when Sogou returns no candidates.
- Treat WeChat as a commentary/discovery source unless it is an official lab/company account or links to a primary artifact. Do not treat reproduced claims, rankings, or report roundups as primary evidence.

## Author, Institution, And Venue Background

- For papers, prefer author/institution/status from arXiv, OpenReview, ACL Anthology, CVF, project pages, official company/research blogs, and Hugging Face organization fields. A Reddit/X/WeChat author is only the source of the lead unless they are also the author/company account for the work.
- For social/WeChat posts, distinguish the post author/account from the work authors.
- For venue status, use exact evidence: OpenReview/acceptance pages, ACL/CVF pages, arXiv `Journal-ref`, or arXiv comments that explicitly say accepted/submitted. Do not infer a venue from topic, lab, or timing.
- When a social post is the reason a work surfaced, final output must include the primary artifact and note the social context only as `额外信息`.
