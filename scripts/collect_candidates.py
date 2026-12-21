#!/usr/bin/env python3
"""Collect T-1 AI/large-model candidates from multiple sources into a JSON pool.

This is a reconstructed functional implementation covering the core sources described
in the skill documentation. External network calls are optional and can be skipped.
"""

import argparse
import json
import re
import sys
import time
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

USER_AGENT = "daily-ai-paper-push/0.1 (reconstructed)"


def fetch_text(url: str, timeout: int = 20) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def fetch_json(url: str, timeout: int = 20) -> Any:
    return json.loads(fetch_text(url, timeout))


def local_yesterday() -> str:
    return (datetime.now().astimezone() - timedelta(days=1)).strftime("%Y-%m-%d")


def date_to_yyyymmdd(date_str: str) -> str:
    return date_str.replace("-", "")


def normalize_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()


def make_candidate(
    cid: str,
    title: str,
    summary: str = "",
    url: str = "",
    arxiv_id: str = "",
    authors: list | None = None,
    sources: list | None = None,
    scores: dict | None = None,
    candidate_type: str = "paper",
) -> dict:
    return {
        "id": cid,
        "title": title,
        "summary": summary,
        "url": url,
        "arxiv_id": arxiv_id or "",
        "authors": authors or [],
        "sources": sources or [],
        "scores": scores or {},
        "candidate_type": candidate_type,
        "publish_time": "",
        "background": {},
    }


def collect_arxiv_api(target_date: str, categories: list[str], limit: int = 100) -> list[dict]:
    ymd = date_to_yyyymmdd(target_date)
    query = " OR ".join(f"cat:{c}" for c in categories)
    url = (
        "https://export.arxiv.org/api/query?"
        + urllib.parse.urlencode({
            "search_query": f"({query}) AND submittedDate:[{ymd}0000 TO {ymd}2359]",
            "sortBy": "submittedDate",
            "sortOrder": "descending",
            "max_results": str(limit),
        })
    )
    try:
        xml = fetch_text(url)
        root = ET.fromstring(xml)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        candidates = []
        for entry in root.findall("atom:entry", ns):
            title = (entry.findtext("atom:title", default="", namespaces=ns) or "").strip().replace("\n", " ")
            summary = (entry.findtext("atom:summary", default="", namespaces=ns) or "").strip()
            id_url = entry.findtext("atom:id", default="", namespaces=ns) or ""
            arxiv_id = id_url.split("/abs/")[-1] if "/abs/" in id_url else ""
            authors = [
                a.findtext("atom:name", default="", namespaces=ns) or ""
                for a in entry.findall("atom:author", ns)
            ]
            candidates.append(
                make_candidate(
                    cid=arxiv_id or normalize_title(title),
                    title=title,
                    summary=summary[:800],
                    url=f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else "",
                    arxiv_id=arxiv_id,
                    authors=authors,
                    sources=["arxiv_api_submitted"],
                    candidate_type="paper",
                )
            )
        return candidates
    except Exception as exc:
        return [{"_error": f"arxiv_api: {exc}"}]


def collect_hf_daily(hf_date: str, limit: int = 50) -> list[dict]:
    url = f"https://huggingface.co/api/daily_papers?date={hf_date}"
    try:
        data = fetch_json(url)
        candidates = []
        for item in data[:limit]:
            paper = item.get("paper") or item
            title = paper.get("title") or ""
            arxiv_id = paper.get("id") or ""
            summary = paper.get("summary") or ""
            authors = [a.get("name", "") for a in paper.get("authors", []) if isinstance(a, dict)]
            upvotes = item.get("upvotes") or paper.get("upvotes") or 0
            candidates.append(
                make_candidate(
                    cid=arxiv_id or normalize_title(title),
                    title=title,
                    summary=summary[:800],
                    url=f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else "",
                    arxiv_id=arxiv_id,
                    authors=authors,
                    sources=["huggingface_daily"],
                    scores={"hf_upvotes": upvotes},
                    candidate_type="paper",
                )
            )
        return candidates
    except Exception as exc:
        return [{"_error": f"hf_daily: {exc}"}]


def collect_papers_cool(target_date: str, categories: list[str]) -> list[dict]:
    # Simplified: papers.cool may be JS-heavy; return empty with note if unreachable
    candidates = []
    for cat in categories[:3]:  # limit to avoid too many requests
        url = f"https://papers.cool/arxiv/{cat}?date={target_date}&sort=1"
        try:
            html = fetch_text(url, timeout=15)
            # Very rough extraction of titles/links if present
            for m in re.finditer(r'href="/arxiv/([^"]+)"[^>]*>([^<]+)', html):
                aid, title = m.group(1), m.group(2).strip()
                if len(title) > 10:
                    candidates.append(
                        make_candidate(
                            cid=aid,
                            title=title,
                            url=f"https://arxiv.org/abs/{aid}",
                            arxiv_id=aid,
                            sources=["papers.cool"],
                            candidate_type="paper",
                        )
                    )
        except Exception:
            continue
    return candidates


def filter_out_of_scope(candidates: list[dict]) -> list[dict]:
    patterns = re.compile(
        r"\b(benchmark|leaderboard|video generation|text-to-video|video diffusion|"
        r"embodied|robotics|robot|navigation|manipulation)\b",
        re.I,
    )
    kept = []
    for c in candidates:
        if c.get("_error"):
            continue
        text = (c.get("title", "") + " " + c.get("summary", "")).lower()
        if patterns.search(text):
            continue
        kept.append(c)
    return kept


def merge_candidates(candidates: list[dict]) -> list[dict]:
    by_id: dict[str, dict] = {}
    for c in candidates:
        if c.get("_error"):
            continue
        key = c.get("arxiv_id") or normalize_title(c.get("title", ""))
        if not key:
            continue
        if key not in by_id:
            by_id[key] = c
        else:
            existing = by_id[key]
            existing["sources"] = list(set(existing.get("sources", []) + c.get("sources", [])))
            if not existing.get("summary") and c.get("summary"):
                existing["summary"] = c["summary"]
            if not existing.get("authors") and c.get("authors"):
                existing["authors"] = c["authors"]
            existing["scores"].update(c.get("scores", {}))
    # Simple score: more sources + any upvotes
    for c in by_id.values():
        c["preliminary_score"] = len(c.get("sources", [])) * 2 + c.get("scores", {}).get("hf_upvotes", 0) * 0.1
    return sorted(by_id.values(), key=lambda x: x.get("preliminary_score", 0), reverse=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="Target date YYYY-MM-DD (default local yesterday)")
    parser.add_argument("--hf-date", help="HF date override (default target+1)")
    parser.add_argument("--out", required=True)
    parser.add_argument("--limit", type=int, default=80)
    # Skip flags for testing / partial runs
    parser.add_argument("--skip-papers-cool", action="store_true")
    parser.add_argument("--skip-arxiv", action="store_true")
    parser.add_argument("--skip-hf", action="store_true")
    parser.add_argument("--skip-reddit", action="store_true")
    parser.add_argument("--skip-x", action="store_true")
    parser.add_argument("--skip-wechat", action="store_true")
    parser.add_argument("--skip-feeds", action="store_true")
    parser.add_argument("--skip-hn", action="store_true")
    parser.add_argument("--skip-hf-posts", action="store_true")
    parser.add_argument("--skip-hf-models", action="store_true")
    parser.add_argument("--skip-github", action="store_true")
    parser.add_argument("--skip-juejin", action="store_true")
    parser.add_argument("--skip-enrich", action="store_true")
    args = parser.parse_args()

    target_date = args.date or local_yesterday()
    hf_date = args.hf_date or (datetime.strptime(target_date, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    categories = ["cs.CL", "cs.AI", "cs.LG", "cs.CV", "cs.IR", "stat.ML", "eess.AS"]

    all_candidates: list[dict] = []
    sources_status: dict[str, Any] = {}
    errors: list[str] = []

    if not args.skip_arxiv:
        arxiv_cands = collect_arxiv_api(target_date, categories, args.limit)
        errs = [c for c in arxiv_cands if "_error" in c]
        if errs:
            errors.extend(c["_error"] for c in errs)
            sources_status["arxiv_api"] = "error"
        else:
            all_candidates.extend(arxiv_cands)
            sources_status["arxiv_api"] = f"ok ({len(arxiv_cands)})"

    if not args.skip_hf:
        hf_cands = collect_hf_daily(hf_date, args.limit)
        errs = [c for c in hf_cands if "_error" in c]
        if errs:
            errors.extend(c["_error"] for c in errs)
            sources_status["huggingface_daily"] = "error"
        else:
            all_candidates.extend(hf_cands)
            sources_status["huggingface_daily"] = f"ok ({len(hf_cands)})"

    if not args.skip_papers_cool:
        pc_cands = collect_papers_cool(target_date, categories)
        all_candidates.extend(pc_cands)
        sources_status["papers.cool"] = f"attempted ({len(pc_cands)})"

    # Other sources are recorded as skipped/unconfigured for this reconstruction
    for name, flag in [
        ("reddit", args.skip_reddit),
        ("x", args.skip_x),
        ("wechat", args.skip_wechat),
        ("feeds", args.skip_feeds),
        ("hn", args.skip_hn),
        ("hf_posts", args.skip_hf_posts),
        ("hf_models", args.skip_hf_models),
        ("github", args.skip_github),
        ("juejin", args.skip_juejin),
    ]:
        sources_status[name] = "skipped" if flag else "not_implemented_in_reconstruction"

    filtered = filter_out_of_scope(all_candidates)
    merged = merge_candidates(filtered)

    result = {
        "target_date": target_date,
        "hf_date": hf_date,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "sources": sources_status,
        "errors": errors,
        "candidate_count_raw": len(all_candidates),
        "candidate_count_deduped": len(merged),
        "candidates": merged[: args.limit],
    }
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"out": args.out, "candidates": len(merged), "errors": len(errors)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
