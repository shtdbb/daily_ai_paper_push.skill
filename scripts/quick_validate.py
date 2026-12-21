#!/usr/bin/env python3
"""Smoke test for daily-ai-paper-push scripts.

Verifies scripts compile, collector returns valid empty structure when skipping sources,
and HTML renderer works on a minimal digest.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    scripts = [
        ROOT / "scripts" / "collect_candidates.py",
        ROOT / "scripts" / "render_digest_html.py",
        ROOT / "scripts" / "fetch_arxiv_artifact.py",
    ]
    for script in scripts:
        result = subprocess.run(
            [sys.executable, "-m", "py_compile", str(script)],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(f"py_compile failed for {script}: {result.stderr}")
            return 1

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        json_path = tmp_path / "candidates.json"
        # Run collector skipping all external sources
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "collect_candidates.py"),
                "--out",
                str(json_path),
                "--skip-papers-cool",
                "--skip-arxiv",
                "--skip-hf",
                "--skip-reddit",
                "--skip-x",
                "--skip-wechat",
                "--skip-feeds",
                "--skip-hn",
                "--skip-hf-posts",
                "--skip-hf-models",
                "--skip-github",
                "--skip-juejin",
                "--skip-enrich",
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(f"collector failed: {result.stderr}")
            return 1
        data = json.loads(json_path.read_text())
        required = {"target_date", "generated_at", "sources", "errors", "candidates"}
        if not required.issubset(data.keys()):
            print(f"missing keys in JSON: {required - set(data.keys())}")
            return 1

        md_path = tmp_path / "sample.md"
        md_path.write_text(
            "**AI/大模型新论文与技术工作日报 (T-1: 2026-12-20)**\n\n"
            "筛选范围：测试。\n\n"
            "1. **Sample Paper**\n\n"
            "* **来源：** arXiv 2605.00001, cs.CL\n"
            "* **作者/机构：** Test Author (arXiv metadata)\n"
            "* **动机：** 测试动机。\n"
            "* **方法：** 测试方法。\n"
            "* **结果：** 测试结果。\n"
            "* **评价：** 测试评价。\n",
            encoding="utf-8",
        )
        html_path = tmp_path / "sample.html"
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "render_digest_html.py"),
                str(md_path),
                "--out",
                str(html_path),
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(f"renderer failed: {result.stderr}")
            return 1
        html = html_path.read_text(encoding="utf-8")
        if "Sample Paper" not in html or "<!doctype html>" not in html.lower():
            print("HTML missing expected content")
            return 1

    print("quick_validate ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
