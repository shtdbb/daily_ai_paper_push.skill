# Changelog

## 2026-12-21
- Initial reconstruction of daily-ai-paper-push skill from provided documentation screenshots.
- Removed all Daxiang (大象) push / connection logic. Primary output is now the Markdown digest file (plus optional HTML reading artifact). User handles any subsequent custom distribution.
- Implemented functional reconstructed versions of collect_candidates.py (core arXiv + HF Daily + papers.cool attempt), fetch_arxiv_artifact.py, render_digest_html.py, and quick_validate.py.
- quick_validate.py passes.
