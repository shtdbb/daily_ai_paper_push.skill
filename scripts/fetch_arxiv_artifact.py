#!/usr/bin/env python3
"""Download arXiv source or readable HTML/PDF for a given id.

Prefers LaTeX source text for reading.
"""

import argparse
import gzip
import io
import json
import re
import sys
import tarfile
import urllib.request
from pathlib import Path


def safe_name(arxiv_id: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_.-]", "_", arxiv_id)


def fetch_bytes(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "daily-ai-paper-push/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def extract_source(data: bytes, out_dir: Path, max_chars: int) -> str:
    texts = []
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:*") as tar:
            for member in tar.getmembers():
                if not member.isfile():
                    continue
                name = member.name.lower()
                if not name.endswith((".tex", ".bib", ".bbl", ".sty", ".cls")):
                    continue
                f = tar.extractfile(member)
                if f is None:
                    continue
                content = f.read().decode("utf-8", errors="ignore")
                # Skip LaTeX comments roughly
                lines = []
                for line in content.splitlines():
                    stripped = line.strip()
                    if stripped.startswith("%") and not stripped.startswith("%%"):
                        continue
                    lines.append(line)
                texts.append("\n".join(lines))
    except (tarfile.TarError, OSError):
        # Try as plain text or gzip
        try:
            if data.startswith(b"\x1f\x8b"):
                data = gzip.decompress(data)
            text = data.decode("utf-8", errors="ignore")
            if text.startswith("%PDF"):
                return ""  # PDF, handle separately
            texts.append(text)
        except Exception:
            return ""

    combined = "\n\n".join(texts)
    if len(combined) > max_chars:
        combined = combined[:max_chars]
    return combined


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("arxiv_id")
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--max-tex-chars", type=int, default=120000)
    parser.add_argument("--download-pdf", action="store_true")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    safe = safe_name(args.arxiv_id)
    work_dir = out_dir / safe
    work_dir.mkdir(exist_ok=True)

    source_text = ""
    try:
        eprint_url = f"https://arxiv.org/e-print/{args.arxiv_id}"
        data = fetch_bytes(eprint_url)
        (work_dir / "source_download.bin").write_bytes(data)
        source_text = extract_source(data, work_dir, args.max_tex_chars)
        if source_text:
            (work_dir / "source_text.txt").write_text(source_text, encoding="utf-8")
    except Exception as exc:
        print(f"e-print failed: {exc}", file=sys.stderr)

    if not source_text:
        try:
            html_url = f"https://arxiv.org/html/{args.arxiv_id}"
            html = fetch_bytes(html_url).decode("utf-8", errors="ignore")
            # Rough clean
            text = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.I | re.S)
            text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.I | re.S)
            text = re.sub(r"<[^>]+>", " ", text)
            text = re.sub(r"\s+", " ", text).strip()
            if len(text) > args.max_tex_chars:
                text = text[: args.max_tex_chars]
            (work_dir / "arxiv_html_text.txt").write_text(text, encoding="utf-8")
            source_text = text
        except Exception as exc:
            print(f"html failed: {exc}", file=sys.stderr)

    if args.download_pdf:
        try:
            pdf_url = f"https://arxiv.org/pdf/{args.arxiv_id}"
            pdf = fetch_bytes(pdf_url)
            (work_dir / "paper.pdf").write_bytes(pdf)
        except Exception as exc:
            print(f"pdf failed: {exc}", file=sys.stderr)

    manifest = {
        "arxiv_id": args.arxiv_id,
        "out_dir": str(work_dir),
        "has_source_text": bool(source_text),
        "source_chars": len(source_text),
    }
    (work_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
