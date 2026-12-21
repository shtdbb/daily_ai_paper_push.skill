#!/usr/bin/env python3
"""Render a daily digest Markdown into a standalone HTML page."""

import argparse
import html
import re
from datetime import datetime
from pathlib import Path


def parse_digest(md: str) -> dict:
    lines = md.splitlines()
    title = "AI/大模型新论文与技术工作日报"
    intro_lines = []
    entries = []
    current = None
    watch = []
    in_watch = False

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("**") and stripped.endswith("**") and "日报" in stripped and not title.startswith("AI"):
            title = stripped.strip("*").strip()
            continue
        m = re.match(r"^(\d+)\.\s+\*\*(.+?)\*\*", stripped)
        if m:
            if current:
                entries.append(current)
            current = {"number": int(m.group(1)), "title": m.group(2).strip(), "fields": []}
            in_watch = False
            continue
        if current is None and stripped and not stripped.startswith("筛选范围"):
            if stripped.startswith("**未展开但可关注**"):
                in_watch = True
                continue
            if not in_watch:
                intro_lines.append(stripped)
            continue
        if in_watch:
            if stripped.startswith("*") or stripped.startswith("-"):
                watch.append(stripped.lstrip("*- ").strip())
            continue
        if current is not None:
            fm = re.match(r"^\*\s+\*\*(.+?)\*\*\s*(.*)", stripped)
            if fm:
                current["fields"].append({"label": fm.group(1).strip(), "content": fm.group(2).strip()})
            elif stripped and current["fields"]:
                current["fields"][-1]["content"] += " " + stripped

    if current:
        entries.append(current)

    return {
        "title": title,
        "intro": "\n".join(intro_lines),
        "entries": entries,
        "watch": watch,
    }


def inline_markdown(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(https?://[^\s<>]+)", r'<a href="\1" target="_blank" rel="noopener">\1</a>', text)
    return text


def render_html(data: dict, generated_at: str) -> str:
    entry_count = len(data["entries"])
    toc_items = "".join(
        f'<li><a href="#entry-{e["number"]}">{e["number"]}. {html.escape(e["title"])}</a></li>'
        for e in data["entries"]
    )
    entry_html = []
    for e in data["entries"]:
        fields = "".join(
            f'<div class="field"><strong>{html.escape(f["label"])}</strong> {inline_markdown(f["content"])}</div>'
            for f in e["fields"]
        )
        entry_html.append(
            f'<article id="entry-{e["number"]}" class="entry">'
            f'<h2>{e["number"]}. {html.escape(e["title"])}</h2>'
            f'{fields}'
            f'</article>'
        )
    watch_html = ""
    if data["watch"]:
        items = "".join(f"<li>{inline_markdown(w)}</li>" for w in data["watch"])
        watch_html = f'<section class="watch"><h2>未展开但可关注</h2><ul>{items}</ul></section>'

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(data["title"])}</title>
<style>
:root {{ color-scheme: light; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; line-height: 1.55; max-width: 820px; margin: 0 auto; padding: 1.2rem; background: #fafafa; color: #222; }}
header.hero {{ background: #fff; padding: 1.4rem; border-radius: 10px; box-shadow: 0 1px 3px rgba(0,0,0,.08); margin-bottom: 1.2rem; }}
header.hero h1 {{ margin: 0 0 .4rem; font-size: 1.35rem; }}
.meta {{ color: #666; font-size: .9rem; }}
nav.toc {{ background: #fff; padding: 1rem 1.2rem; border-radius: 10px; margin-bottom: 1.2rem; position: sticky; top: 0; box-shadow: 0 1px 3px rgba(0,0,0,.08); }}
nav.toc ol {{ margin: .4rem 0 0; padding-left: 1.2rem; }}
article.entry {{ background: #fff; padding: 1.2rem; border-radius: 10px; margin-bottom: 1rem; box-shadow: 0 1px 3px rgba(0,0,0,.08); }}
article.entry h2 {{ margin-top: 0; font-size: 1.15rem; }}
.field {{ margin: .45rem 0; }}
.watch {{ background: #fff8e6; padding: 1rem; border-radius: 10px; }}
a {{ color: #0b57d0; }}
@media (max-width: 820px) {{ body {{ padding: .6rem; }} }}
</style>
</head>
<body>
<header class="hero">
  <h1>{html.escape(data["title"])}</h1>
  <div class="meta">生成时间：{generated_at} · 条目数：{entry_count}</div>
  <p>{inline_markdown(data["intro"])}</p>
</header>
<nav class="toc">
  <strong>目录</strong>
  <ol>{toc_items}</ol>
</nav>
{"".join(entry_html)}
{watch_html}
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("markdown")
    parser.add_argument("--out", help="Output HTML path (default: same name .html)")
    args = parser.parse_args()

    md_path = Path(args.markdown)
    if not md_path.is_file():
        print(f"Markdown not found: {md_path}", file=sys.stderr)
        return 1
    md = md_path.read_text(encoding="utf-8")
    data = parse_digest(md)
    out_path = Path(args.out) if args.out else md_path.with_suffix(".html")
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    html_content = render_html(data, generated_at)
    out_path.write_text(html_content, encoding="utf-8")
    print(out_path)
    return 0


if __name__ == "__main__":
    import sys
    raise SystemExit(main())
