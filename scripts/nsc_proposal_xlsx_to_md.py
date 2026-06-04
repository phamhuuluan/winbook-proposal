#!/usr/bin/env python3
"""Convert NSC_Winbook_Proposal.xlsx to markdown under docs/nsc/."""
from __future__ import annotations

import re
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from openpyxl import load_workbook
from openpyxl.cell.cell import MergedCell

from nsc_table_utils import dedupe_horizontal_merge, normalize_table_rows

ROOT = Path(__file__).resolve().parents[1]
XLSX = ROOT / "NSC_Winbook_Proposal.xlsx"
OUT_DIR = ROOT / "docs" / "nsc"

# Chỉ banner đầu file — không khớp "NSC Software" trong cột Trách nhiệm (bảng chi phí)
NSC_HEADER_MARKERS = (
    "contact@nscsoftware.com",
    "Premier Software Development",
    "NSC SOFTWARE CO",
    "Vietnam's Premier Software",
)

SHEET_FILES = {
    "Proposal Cover": "00-proposal-cover.md",
    "Overview": "01-overview.md",
    "Epics": "02-epics.md",
    "Team Structure": "03-team-structure.md",
    "Features": "04-features.md",
    "Assumption": "05-assumptions.md",
    "Sprint Timeline": "06-sprint-timeline.md",
    "Proposed Cost": "07-proposed-cost.md",
    "Phase 0": "08-phase-0.md",
    "Phase 1": "09-phase-1.md",
    "Risks & Mitigation": "10-risks-mitigation.md",
    "Case Study": "11-case-study.md",
}


def slug(s: str) -> str:
    s = s.strip().lower()
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE)
    return re.sub(r"[-\s]+", "-", s).strip("-") or "section"


def cell_value(ws, row: int, col: int):
    cell = ws.cell(row=row, column=col)
    if isinstance(cell, MergedCell):
        for merged in ws.merged_cells.ranges:
            if cell.coordinate in merged:
                cell = ws.cell(row=merged.min_row, column=merged.min_col)
                break
    v = cell.value
    if v is None:
        return ""
    if isinstance(v, float) and v == int(v):
        return str(int(v))
    return str(v).strip()


def is_nsc_branding_row(vals: list[str]) -> bool:
    joined = " ".join(vals).lower()
    return any(m.lower() in joined for m in NSC_HEADER_MARKERS)


def escape_md(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("|", "\\|")
    return text.replace("\n", "<br>")


def row_values(ws, row: int, min_col: int, max_col: int) -> list[str]:
    raw = [cell_value(ws, row, c) for c in range(min_col, max_col + 1)]
    return dedupe_horizontal_merge(raw)


def trim_empty_cols(matrix: list[list[str]]) -> list[list[str]]:
    if not matrix:
        return matrix
    max_c = max(len(r) for r in matrix)
    padded = [r + [""] * (max_c - len(r)) for r in matrix]
    keep = []
    for c in range(max_c):
        if any(padded[r][c] for r in range(len(padded))):
            keep.append(c)
    if not keep:
        return []
    return [[row[c] for c in keep] for row in padded]


def to_md_table(rows: list[list[str]]) -> str:
    rows = normalize_table_rows(trim_empty_cols(rows))
    if not rows:
        return ""
    lines = []
    header = rows[0]
    lines.append("| " + " | ".join(escape_md(c) or " " for c in header) + " |")
    lines.append("| " + " | ".join("---" for _ in header) + " |")
    for r in rows[1:]:
        lines.append("| " + " | ".join(escape_md(c) for c in r) + " |")
    return "\n".join(lines)


def detect_content_bounds(ws) -> tuple[int, int, int, int]:
    min_r, max_r = ws.max_row + 1, 0
    min_c, max_c = ws.max_column + 1, 0
    for r in range(1, ws.max_row + 1):
        for c in range(1, ws.max_column + 1):
            if cell_value(ws, r, c):
                min_r = min(min_r, r)
                max_r = max(max_r, r)
                min_c = min(min_c, c)
                max_c = max(max_c, c)
    if max_r == 0:
        return 1, 1, 1, 1
    return min_r, max_r, min_c, max_c


def _title_like(t: str) -> bool:
    return len(t) < 120 and (
        t.isupper()
        or t.startswith("WINBOOK")
        or re.match(r"^\d{2}\.", t)
        or t.startswith("CHÚ THÍCH")
        or t.endswith("Setup")
        or "Subtotal" in t
        or re.match(r"^\d+\.", t)
    )


def is_section_title(vals: list[str]) -> bool:
    non_empty = [v for v in vals if v]
    if not non_empty:
        return False
    # Merged section banner (same title in nhiều cột, vd. "1. ĐƠN GIÁ...")
    if len(set(non_empty)) == 1:
        return _title_like(non_empty[0])
    if len(non_empty) == 1:
        return _title_like(non_empty[0])
    return False


def is_table_header(vals: list[str]) -> bool:
    filled = sum(1 for v in vals if v)
    return filled >= 2 and not is_section_title(vals)


def sheet_to_markdown(ws) -> str:
    min_r, max_r, min_c, max_c = detect_content_bounds(ws)
    parts: list[str] = []
    title = ws.title
    parts.append(f"# {title}\n")

    r = min_r
    while r <= max_r:
        vals = row_values(ws, r, min_c, max_c)
        if not any(vals) or is_nsc_branding_row(vals):
            r += 1
            continue

        if is_section_title(vals):
            t = next(v for v in vals if v)
            level = 2 if t.startswith("WINBOOK") or t.isupper() else 3
            parts.append(f"\n{'#' * level} {t}\n")
            r += 1
            continue

        # Collect table block
        if is_table_header(vals) or (sum(1 for v in vals if v) >= 2):
            block: list[list[str]] = []
            while r <= max_r:
                row = row_values(ws, r, min_c, max_c)
                if not any(row):
                    if block:
                        break
                    r += 1
                    continue
                if is_nsc_branding_row(row):
                    r += 1
                    continue
                filled = sum(1 for v in row if v)
                if block and filled <= 1 and not is_section_title(row):
                    # prose line between tables
                    if len(block) >= 2:
                        break
                if filled == 1 and is_section_title(row):
                    break
                if filled == 1 and block:
                    break
                block.append(row)
                r += 1
            if len(block) >= 2:
                parts.append(to_md_table(block) + "\n")
            elif len(block) == 1:
                text = next((v for v in block[0] if v), "")
                if text:
                    parts.append(text + "\n")
            continue

        # Single prose cell (often col B)
        text = next((v for v in vals if v), "")
        if text:
            parts.append(text + "\n")
        r += 1

    return "\n".join(parts).strip() + "\n"


def build_readme(sheets: list[str]) -> str:
    lines = [
        "# NSC — Winbook Proposal",
        "",
        "Tài liệu đề xuất **NSC Software** cho dự án Winbook MVP v1.",
        "",
        "## Mục lục",
        "",
    ]
    for sheet, fname in SHEET_FILES.items():
        if sheet in sheets:
            title = fname.replace(".md", "").split("-", 1)[-1].replace("-", " ").title()
            lines.append(f"- [{sheet}]({fname})")
    lines.append("")
    return "\n".join(lines)


def main():
    wb = load_workbook(XLSX, data_only=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for sheet_name, filename in SHEET_FILES.items():
        if sheet_name not in wb.sheetnames:
            continue
        md = sheet_to_markdown(wb[sheet_name])
        (OUT_DIR / filename).write_text(md, encoding="utf-8")
        print(f"Wrote {filename}")

    readme = build_readme(wb.sheetnames)
    (OUT_DIR / "README.md").write_text(readme, encoding="utf-8")
    print("Wrote README.md")


if __name__ == "__main__":
    main()
