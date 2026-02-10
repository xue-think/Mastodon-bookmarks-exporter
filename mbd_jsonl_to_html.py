#!/usr/bin/env python3

import json
import argparse
import math
from datetime import datetime
from pathlib import Path

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>
body {{
  font-family: system-ui, -apple-system, BlinkMacSystemFont, sans-serif;
  background: #fafafa;
  color: #222;
  max-width: 730px;
  margin: 60px auto;
  padding: 0 20px;
  line-height: 1.7;

  /* bigger font */
  font-size: 1.25em;
}}

article {{
  margin-bottom: 48px;
}}

time {{
  display: block;
  font-size: 0.9em;
  color: #666;
  margin-bottom: 8px;
}}

.content p {{
  margin: 0.6em 0;
}}

nav {{
  margin-top: 60px;
  font-size: 0.9em;
}}

nav a {{
  margin-right: 12px;
  color: #444;
  text-decoration: none;
}}
</style>
</head>
<body>

<h1>{heading}</h1>

{entries}

<nav>
{nav}
</nav>

</body>
</html>
"""

def format_date(iso):
    try:
        return datetime.fromisoformat(iso.replace("Z", "+00:00")).strftime("%Y-%m-%d")
    except Exception:
        return iso

def render_entry(item):
    date = format_date(item.get("created_at", ""))
    content = item.get("content_html", "")
    return f"""<article>
<time>{date}</time>
<div class="content">
{content}
</div>
</article>"""

def main(input_jsonl: Path, output_dir: Path, per_page: int):
    output_dir.mkdir(parents=True, exist_ok=True)

    items = []
    with open(input_jsonl, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            items.append(json.loads(line))

    # 新 → 旧
    items.sort(key=lambda x: x.get("created_at", ""), reverse=True)

    total_pages = math.ceil(len(items) / per_page)

    for page in range(total_pages):
        start = page * per_page
        end = start + per_page
        page_items = items[start:end]

        entries_html = "\n".join(render_entry(it) for it in page_items)

        nav_links = []
        if page > 0:
            nav_links.append(f'<a href="page_{page}.html">← 上一页</a>')
        if page < total_pages - 1:
            nav_links.append(f'<a href="page_{page+2}.html">下一页 →</a>')

        html = HTML_TEMPLATE.format(
            title="Mastodon Archive",
            heading=f"Archive · Page {page+1}",
            entries=entries_html,
            nav=" ".join(nav_links)
        )

        filename = output_dir / f"page_{page+1}.html"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(html)

    print(f"✓ Generated {total_pages} pages in {output_dir}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Convert Mastodon status JSONL to paginated HTML pages"
    )
    parser.add_argument("input_jsonl", help="Input JSONL file")
    parser.add_argument(
        "output_dir",
        nargs="?",
        help="Output directory for HTML files (default: html/)"
    )
    parser.add_argument(
        "--per-page",
        type=int,
        default=25,
        help="Entries per page (default: 25)"
    )
    args = parser.parse_args()

    input_path = Path(args.input_jsonl)
    output_path = Path(args.output_dir) if args.output_dir else Path("html")

    main(input_path, output_path, args.per_page)
