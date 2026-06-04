#!/usr/bin/env python3
"""
Tạo docs/Xac-dinh-tinh-nang-WinEdu-MASTER-viewer.html từ Xác định tính năng.md.

Cách chạy (một lần cài markdown vào thư mục local):
  pip install markdown -t .htmlgen
  PYTHONPATH=.htmlgen python3 scripts/build-xac-dinh-html.py

Hoặc: pip install markdown  (global/user) rồi python3 scripts/build-xac-dinh-html.py
"""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / ".htmlgen"))

import markdown  # noqa: E402
from markdown.extensions.toc import slugify_unicode  # noqa: E402

MD_PATH = REPO / "Xác định tính năng.md"
OUT_PATH = REPO / "docs/Xac-dinh-tinh-nang-WinEdu-MASTER-viewer.html"

CSS = """
:root {
  --bg: #f6f8fb;
  --card: #ffffff;
  --text: #1a2332;
  --muted: #5a6b7d;
  --accent: #0d5c8c;
  --accent2: #c45c26;
  --border: #d8e1ec;
  --code-bg: #eef2f8;
  --shadow: 0 2px 12px rgba(13, 92, 140, 0.08);
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  font-size: 15px;
  line-height: 1.65;
  color: var(--text);
  background: var(--bg);
}
.top-banner {
  background: linear-gradient(135deg, #0a3d5c 0%, #0d5c8c 45%, #156a94 100%);
  color: #fff;
  padding: 1.75rem 1.5rem 2rem;
  box-shadow: var(--shadow);
}
.top-banner h1 { margin: 0 0 0.5rem; font-size: 1.55rem; font-weight: 700; letter-spacing: -0.02em; }
.top-banner .sub {
  opacity: 0.92;
  font-size: 0.95rem;
  max-width: 52rem;
}
.top-banner .meta {
  margin-top: 1rem;
  font-size: 0.82rem;
  opacity: 0.85;
}
.wrap { max-width: 58rem; margin: 0 auto; padding: 0 1.25rem 3rem; }
.doc-card {
  background: var(--card);
  margin-top: -1.25rem;
  border-radius: 12px;
  padding: 2rem 1.75rem 2.5rem;
  box-shadow: var(--shadow);
  border: 1px solid var(--border);
}
.doc-card :first-child { margin-top: 0; }
h1, h2, h3, h4, h5, h6 {
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.3;
  color: #0f2744;
}
h1 { font-size: 1.75rem; margin: 2rem 0 1rem; border-bottom: 2px solid var(--accent); padding-bottom: 0.35rem; }
h2 { font-size: 1.35rem; margin: 2.25rem 0 0.85rem; color: var(--accent); }
h3 { font-size: 1.12rem; margin: 1.75rem 0 0.65rem; }
h4 { font-size: 1.02rem; margin: 1.35rem 0 0.5rem; color: #2c4a66; }
h5, h6 { font-size: 0.95rem; margin: 1rem 0 0.4rem; }
p { margin: 0.75rem 0; }
a { color: var(--accent); text-decoration: none; border-bottom: 1px solid rgba(13, 92, 140, 0.25); }
a:hover { border-bottom-color: var(--accent); color: #094a70; }
blockquote {
  margin: 1rem 0;
  padding: 0.65rem 1rem 0.65rem 1rem;
  border-left: 4px solid var(--accent2);
  background: #fff8f3;
  color: #4a3528;
  border-radius: 0 8px 8px 0;
}
ul, ol { margin: 0.6rem 0 0.6rem 1.25rem; padding-left: 0.25rem; }
li { margin: 0.25rem 0; }
hr {
  border: none;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--border), transparent);
  margin: 2rem 0;
}
table {
  width: 100%;
  border-collapse: collapse;
  margin: 1rem 0;
  font-size: 0.88rem;
  box-shadow: 0 1px 4px rgba(0,0,0,0.04);
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid var(--border);
}
.table-scroll { overflow-x: auto; margin: 1rem 0; -webkit-overflow-scrolling: touch; border-radius: 8px; }
thead th {
  background: linear-gradient(180deg, #e8f0f7, #dce8f2);
  color: #0f2744;
  font-weight: 600;
  text-align: left;
}
th, td {
  border: 1px solid var(--border);
  padding: 0.5rem 0.65rem;
  vertical-align: top;
}
tbody tr:nth-child(even) { background: #fafcfe; }
tbody tr:hover { background: #f0f6fc; }
code {
  font-family: ui-monospace, "Cascadia Code", "SF Mono", Menlo, monospace;
  font-size: 0.86em;
  background: var(--code-bg);
  padding: 0.12em 0.35em;
  border-radius: 4px;
}
pre {
  background: #0f172a;
  color: #e2e8f0;
  padding: 1rem 1.1rem;
  border-radius: 8px;
  overflow-x: auto;
  font-size: 0.82rem;
  line-height: 1.5;
  margin: 1rem 0;
}
pre code { background: none; color: inherit; padding: 0; }
strong { font-weight: 600; color: #142a40; }
.doc-footer {
  text-align: center;
  color: var(--muted);
  font-size: 0.82rem;
  margin-top: 2rem;
  padding: 1rem;
}
@media print {
  body { background: #fff; font-size: 11pt; }
  .top-banner { background: #0d5c8c; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .doc-card { box-shadow: none; border: none; padding: 0; margin-top: 0; }
  a { color: #000; border: none; }
  pre { white-space: pre-wrap; word-break: break-all; }
}
"""


def main() -> None:
    text = MD_PATH.read_text(encoding="utf-8")
    md = markdown.Markdown(
        extensions=["extra", "toc"],
        extension_configs={"toc": {"slugify": slugify_unicode}},
    )
    body = md.convert(text)
    body = body.replace("<table>", '<div class="table-scroll"><table>')
    body = body.replace("</table>", "</table></div>")

    html_doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Xác định tính năng — WinEdu (Ver 1 + Ver 2)</title>
<meta name="description" content="WinEdu: bài toán tổng quát, baseline, scope R1/R2, MoSCoW & phụ trợ, màn hình/UX, NFR & kiến trúc tham chiếu, phụ lục xlsx & FigJam.">
<style>
{CSS}
</style>
</head>
<body>
<header class="top-banner">
  <div class="wrap">
    <h1>Xác định tính năng — WinEdu</h1>
    <p class="sub">Bản xem trực quan (offline-friendly): nguồn Markdown <code>Xác định tính năng.md</code> trong repo WINBOOK — mô tả tính năng &amp; phạm vi Ver 1 + Ver 2.</p>
    <p class="meta">Xuất HTML: {date.today().isoformat()} · Mở file bằng trình duyệt — không cần server. Tái tạo: <code>python3 scripts/build-xac-dinh-html.py</code></p>
  </div>
</header>
<div class="wrap">
  <article class="doc-card doc">
{body}
  </article>
  <p class="doc-footer">WinEdu / WINBOOK — tài liệu nội bộ &amp; chia sẻ có kiểm soát. Liên kết tới file <code>.md</code> trong repo có thể không hoạt động nếu chỉ gửi mỗi file HTML.</p>
</div>
</body>
</html>
"""
    OUT_PATH.write_text(html_doc, encoding="utf-8")
    print(f"OK: {OUT_PATH} ({OUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
