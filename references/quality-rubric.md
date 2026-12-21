# Quality Rubric

Score candidates after the first deduped pool. Do not publish items below the bar just because they have upvotes or come from a famous lab.

## Minimum Bar

A selected item should usually score at least 14/24, with no fatal red flags.

| Dimension | 0 | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- | --- |
| Relevance | Not AI/large-model adjacent | Peripheral | Relevant niche | Clearly useful for AI algorithm roles | Central to LLM/multimodal/AIGC practice |
| Novelty | Repackaging | Minor variant | Reasonable combination | Clear new idea/diagnosis | Strongly original or reframes a problem |
| Evidence | No real eval | Toy/demo only | Limited eval | Solid baselines/ablations | Strong, stress-tested, reproducible evidence |
| Practical Value | No actionable takeaway | Interesting only | Useful to a narrow group | Broadly useful method/system | Likely to influence practice soon |
| Credibility | Unverified/social-only | Claims exceed evidence | Primary source exists but weak | Credible primary artifact | Strong source plus code/data/review/industry details |
| Reading Payoff | Hard to explain why it matters | One small detail | Worth a short mention | Worth a full summary | Must-read for target audience |

## Positive Signals

- Identifies a concrete failure mode and validates it with experiments.
- Improves a real bottleneck: inference speed, memory, data quality, evaluation reliability, post-training stability, multimodal controllability, agent verification, or safety.
- Includes credible ablations, baselines, scaling analysis, error analysis, code, data, or project artifacts.
- Has strong venue/review status, but only as supporting evidence.
- An industrial report gives enough technical detail to reproduce or adapt the method.

## Red Flags

- The main claim is a benchmark leaderboard bump without a clear mechanism or diagnosis.
- The work is mainly a benchmark, leaderboard, or dataset release, even if the numbers are strong.
- The work is mainly about video generation, text-to-video, video diffusion, or video synthesis.
- The work is mainly about embodied AI, robotics, navigation, manipulation, or other robot-centric tasks.
- The method is an agent/pipeline wrapper with many modules but weak experimental isolation.
- The result depends on private data/model access and gives little reusable detail.
- The paper overclaims AGI/autonomous research/product impact from narrow experiments.
- Social excitement is not backed by paper, code, demo, or author/company source.
- Reddit/X engagement is the only reason to include it, with no reproducible detail, primary artifact, author/company account, or clear technical question.
- Third-party social snapshots are stale, missing the original post URL, or cannot be reconciled with a primary artifact or direct author/company account.
- WeChat article is a generic news roundup, repost, course advertisement, report download teaser, or unsupported commentary without a primary artifact or official source.
- Author/institution or venue status is guessed from the title, domain, or popularity rather than sourced from metadata, project pages, author/company profiles, or venue pages.
- It is mostly a survey unless it provides a genuinely useful taxonomy or technical map for current work.
- It is a dataset/benchmark without evidence that it changes model conclusions or exposes a real gap.

## Tie-Breaking

Prefer:

1. Work with reusable technical insight over pure popularity.
2. Work that changes how practitioners train, evaluate, deploy, or debug systems.
3. New evidence about failure modes over another incremental SOTA claim.
4. High-signal industrial reports with concrete recipes over under-evaluated academic drafts.
5. Diverse coverage across reasoning/post-training, multimodal/AIGC, agents, systems, and eval/safety, while staying out of benchmark/video-generation/embodied scope.

For social/WeChat leads, prefer posts by authors, company/research accounts, maintainers, or practitioners sharing reproducible experiments. Treat generic hype threads and low-context industry digests as discovery noise even when engagement is high.

## Related-Work Check

Before finalizing a full entry, search for at least one of:

- the exact title;
- the method acronym;
- the core phrase plus "OpenReview", "ICLR", "NeurIPS", "ICML", "ACL", "arXiv";
- obvious predecessor names mentioned in the paper.

If a near-duplicate exists, either reject the item or explain the relationship in `额外信息`.
