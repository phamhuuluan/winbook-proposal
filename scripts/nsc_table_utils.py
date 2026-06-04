"""Normalize Excel-exported table cells for Winbook implementation proposal Markdown/HTML."""
from __future__ import annotations

import re
from typing import Iterable

ENG_MD_TOTAL = 316
ENG_RATE_USD = 90
ENG_FEE_USD = ENG_MD_TOTAL * ENG_RATE_USD  # 28,500
MVP_TARGET_USD = 30_000  # Gói MVP mục tiêu (engineering + triển khai)
ROADMAP_TOTAL_VND = 1_400_000_000  # Tổng roadmap sản phẩm theo BRD (không chỉ MVP)
MVP_FX_VND = 25_500
# Quy đổi đồng nhất: USD trước, VND = USD × tỷ giá (cùng công thức MVP ~$30K → ~765M VND)
ROADMAP_TOTAL_USD = round(ROADMAP_TOTAL_VND / MVP_FX_VND)
ROADMAP_TOTAL_VND_IMPL = ROADMAP_TOTAL_USD * MVP_FX_VND  # khớp tỷ giá (≈ 1,4 tỷ)
MVP_VND_IMPL = MVP_TARGET_USD * MVP_FX_VND  # ~765M — gói triển khai MVP
POST_MVP_VND = ROADMAP_TOTAL_VND_IMPL - MVP_VND_IMPL
MVP_FN_COMMITTED = 238
WEEKS_DISCOVERY = 1
WEEKS_DEV = 10
DAYS_PER_MONTH = 20

# Đơn giá ngày tham chiếu — team tinh gọn (blended $90/MD trong hợp đồng)
ROLE_DAILY_RATES_USD: dict[str, int] = {
    "tech lead / architect": 90,
    "senior full-stack developer": 90,
    "full-stack developer": 90,
    "product owner / ba": 90,
    "qa engineer": 90,
    "devops engineer": 90,
}

EXCEL_ERR_RE = re.compile(r"^#(DIV/0!|REF!|VALUE!|N/A|NAME\?|NULL!|NUM!)$", re.I)


def is_excel_error(s: str) -> bool:
    return bool(s and EXCEL_ERR_RE.match(str(s).strip()))


def dedupe_horizontal_merge(vals: list[str]) -> list[str]:
    """Collapse adjacent identical cells from horizontal merges."""
    out: list[str] = []
    i = 0
    while i < len(vals):
        out.append(vals[i])
        if i + 1 < len(vals) and vals[i] and vals[i] == vals[i + 1]:
            i += 2
        else:
            i += 1
    return out


def pad_row(row: list[str], width: int) -> list[str]:
    return (list(row) + [""] * width)[:width]


def _as_float(s: str) -> float | None:
    if s is None:
        return None
    t = str(s).strip().replace(",", "").replace("$", "").replace(" ", "")
    if not t or t in ("—", "-", "N/A"):
        return None
    try:
        return float(t)
    except ValueError:
        return None


def fmt_usd(n: float) -> str:
    if abs(n - round(n)) < 0.01:
        return f"${int(round(n)):,}"
    return f"${n:,.2f}"


def fmt_vnd_ty(vnd: int) -> str:
    """VND dạng tỷ (vd. 1_400_000_000 → «≈ 1,4 tỷ VND»)."""
    ty = vnd / 1_000_000_000
    whole = int(ty)
    frac = int(round((ty - whole) * 10))
    if frac == 0:
        return f"≈ {whole} tỷ VND"
    return f"≈ {whole},{frac} tỷ VND"


def fmt_vnd_m(vnd: int) -> str:
    m = vnd // 1_000_000
    return f"~{m:,} triệu VND"


def roadmap_cost_usd_vnd(*, prefix_usd: str = "~") -> str:
    """Nhãn roadmap: USD quy đổi từ VND anchor @ MVP_FX_VND."""
    usd = f"{prefix_usd}${ROADMAP_TOTAL_USD:,}"
    return f"{usd} · {fmt_vnd_ty(ROADMAP_TOTAL_VND_IMPL)}"


def roadmap_cost_vnd_only() -> str:
    return fmt_vnd_ty(ROADMAP_TOTAL_VND_IMPL)


def fmt_daily_rate(n: float) -> str:
    return f"${int(round(n))}"


def fmt_percent_ratio(n: float) -> str:
    if not (0 < n <= 1):
        return str(n)
    pct = n * 100
    if abs(pct - round(pct)) < 0.01:
        return f"{int(round(pct))}%"
    return f"{pct:.2f}%"


def sanitize_excel_error(value: str, header: str = "") -> str:
    if not is_excel_error(value):
        return value
    h = header.lower()
    if "%" in h:
        return "— (chưa có tổng để tính %)"
    return "—"


def format_cell(value: str, header: str, row_label: str = "") -> str:
    """Format a single table cell for display."""
    if not value:
        return ""
    if is_excel_error(value):
        return sanitize_excel_error(value, header)

    h = header.lower()
    label = row_label.lower()
    num = _as_float(value)

    if num is not None:
        if "daily rate" in h and num > 0:
            return fmt_daily_rate(num)
        if "monthly cost" in h and num > 0:
            return fmt_usd(num)
        if "cost (usd)" in h or "total cost" in h:
            if num == 0 and "engineering" not in label and "grand total" not in label:
                if any(x in label for x in ("infrastructure", "content", "marketing", "contingency")):
                    return "— (Winbook chi trực tiếp / chưa nhập)"
                return "—"
        if "số tiền" in h and num == 0:
            return "—"
        if ("% eng" in h or "% tổng" in h) and 0 < num <= 1:
            return fmt_percent_ratio(num)
        if "ghi chú" in h and 0 < num < 1 and num != 1:
            return fmt_percent_ratio(num)
        if "headcount" in h or "fte" in h:
            return str(int(num)) if num == int(num) else str(num)
        if "effort" in h or "(md)" in h:
            if num == int(num):
                return str(int(num))
        if "rate" in h and "usd" in h and num > 0:
            if num == int(num):
                return str(int(num))
            return str(num)

    return value


def _fix_grand_total_engineering(hdr: list[str], row: list[str]) -> list[str]:
    parts = dedupe_horizontal_merge(row)
    if len(parts) >= 5 and parts[0].startswith("Grand Total"):
        md = _as_float(parts[1])
        rate = _as_float(parts[2])
        note = parts[-1] if len(parts) > 3 else ""
        if md and rate:
            cost = fmt_usd(md * rate)
            return pad_row([parts[0], "—", str(int(md)), str(int(rate)), cost, note], len(hdr))
    return pad_row(row, len(hdr))


def _fix_mvp_total_row(hdr: list[str], row: list[str]) -> list[str]:
    parts = dedupe_horizontal_merge(row)
    if parts and "TỔNG ĐẦU TƯ MVP" in parts[0]:
        vnd = next((p for p in parts if "VND" in p or "tỷ" in p), "")
        return pad_row([parts[0], "—", "—", "—", "—", vnd], len(hdr))
    return pad_row(row, len(hdr))


def _fix_engineering_fee_total(hdr: list[str], row: list[str]) -> list[str]:
    parts = dedupe_horizontal_merge(row)
    if parts and parts[0].startswith("Tổng Engineering"):
        note = parts[-1] if len(parts) > 1 else ""
        return pad_row(
            [parts[0], "—", "100%", fmt_usd(ENG_FEE_USD), note, ""],
            len(hdr),
        )
    return pad_row(row, len(hdr))


def _enrich_engineering_mvp_row(hdr: list[str], row: list[str]) -> list[str]:
    row = pad_row(row, len(hdr))
    if row[0].startswith("Engineering MVP"):
        for i, h in enumerate(hdr):
            if "cost" in h.lower():
                row[i] = fmt_usd(ENG_FEE_USD)
            if "%" in h and is_excel_error(row[i]):
                row[i] = "— (xem tổng MVP bên dưới)"
    return row


def _enrich_milestone_amount(hdr: list[str], row: list[str]) -> list[str]:
    row = pad_row(row, len(hdr))
    if not row[0] or not row[0].startswith("M"):
        return row
    pct_i = amt_i = None
    for i, h in enumerate(hdr):
        hl = h.lower()
        if "%" in hl and "eng" in hl:
            pct_i = i
        if "tiền" in hl or ("số" in hl and "usd" in hl):
            amt_i = i
    if pct_i is None:
        return row
    pct = _as_float(row[pct_i])
    if pct is not None and 0 < pct <= 1:
        row[pct_i] = fmt_percent_ratio(pct)
        if amt_i is not None:
            cur = row[amt_i]
            if not cur or cur in ("0", "—") or _as_float(cur) == 0:
                row[amt_i] = fmt_usd(ENG_FEE_USD * pct)
    return row


def _role_key(label: str) -> str:
    return label.strip().lower()


def _enrich_role_rate_row(hdr: list[str], row: list[str]) -> list[str]:
    """Fill daily rate & monthly cost from reference rate card."""
    row = pad_row(row, len(hdr))
    role = _role_key(row[0] if row else "")
    if not role or role.startswith("subtotal"):
        return row
    rate = ROLE_DAILY_RATES_USD.get(role)
    if rate is None:
        return row

    fte_i = rate_i = days_i = monthly_i = None
    for i, h in enumerate(hdr):
        hl = h.lower()
        if "headcount" in hl or "fte" in hl:
            fte_i = i
        if "daily rate" in hl:
            rate_i = i
        if "days/month" in hl or "days" in hl:
            days_i = i
        if "monthly cost" in hl:
            monthly_i = i

    fte = _as_float(row[fte_i]) if fte_i is not None else None
    days = _as_float(row[days_i]) if days_i is not None else DAYS_PER_MONTH
    if rate_i is not None:
        row[rate_i] = str(rate)
    if monthly_i is not None and fte is not None and days:
        row[monthly_i] = fmt_usd(fte * rate * days)
    return row


def _enrich_role_rate_subtotal(hdr: list[str], rows: list[list[str]]) -> None:
    """Set subtotal row for monthly cost column."""
    monthly_i = next((i for i, h in enumerate(hdr) if "monthly cost" in h.lower()), None)
    if monthly_i is None:
        return
    total = 0.0
    for row in rows[1:]:
        if not row[0] or "subtotal" in row[0].lower():
            continue
        v = _as_float(row[monthly_i])
        if v:
            total += v
    for row in rows[1:]:
        if row[0] and "subtotal" in row[0].lower():
            row[monthly_i] = fmt_usd(total) if total else "—"
            break


def _enrich_phase_cost(hdr: list[str], row: list[str]) -> list[str]:
    row = pad_row(row, len(hdr))
    if not row[0] or not row[0].startswith("Phase "):
        return row
    md_i = rate_i = cost_i = None
    for i, h in enumerate(hdr):
        hl = h.lower()
        if "effort" in hl or "(md)" in hl:
            md_i = i
        if "rate" in hl:
            rate_i = i
        if "total cost" in hl or "cost" in hl:
            cost_i = i
    if md_i is None or rate_i is None or cost_i is None:
        return row
    md = _as_float(row[md_i])
    rate = _as_float(row[rate_i])
    if md and rate and rate > 0:
        row[cost_i] = fmt_usd(md * rate)
    elif md and (not rate or rate == 0):
        row[rate_i] = str(ENG_RATE_USD)
        row[cost_i] = fmt_usd(md * ENG_RATE_USD)
    return row


def is_banner_row(row: list[str]) -> bool:
    non = [x for x in row if x]
    if len(non) < 2:
        return False
    return len(set(non)) == 1 and bool(re.match(r"^\d+\.", non[0]))


def is_header_like(row: list[str]) -> bool:
    if is_banner_row(row):
        return False
    labels = " ".join(x.lower() for x in row if x)
    first = (row[0] or "").strip().lower()
    header_starts = (
        "vai trò",
        "phase",
        "milestone",
        "hạng mục",
        "workstream",
        "epic id",
        "layer",
        "technology",
        "assumption",
        "risk",
        "#",
        "workstream",
    )
    if any(first.startswith(k) or first == k for k in header_starts):
        return True
    if first in ("epic", "module"):
        return True
    return False


def strip_table_banners(rows: list[list[str]]) -> list[list[str]]:
    """Remove merged Excel section title rows wrongly captured as table rows."""
    if not rows:
        return rows
    cleaned = list(rows)
    while len(cleaned) > 1 and is_banner_row(cleaned[0]):
        cleaned = cleaned[1:]
    if len(cleaned) >= 2 and is_banner_row(cleaned[0]):
        return []
    # Banner then real header (Phase / Milestone / Vai trò…)
    if len(cleaned) >= 3 and is_banner_row(cleaned[0]) and is_header_like(cleaned[1]):
        cleaned = cleaned[1:]
    return cleaned


def normalize_table_rows(rows: list[list[str]]) -> list[list[str]]:
    """Apply merge dedupe, Excel error cleanup, and known cost formulas."""
    rows = strip_table_banners(rows)
    if len(rows) < 2:
        return rows
    hdr = rows[0]
    out: list[list[str]] = [hdr]
    hdr_joined = " ".join(hdr).lower()

    for raw in rows[1:]:
        row = pad_row(dedupe_horizontal_merge(raw), len(hdr))
        label = row[0] if row else ""

        # Skip duplicate header line inside body
        if is_header_like(row) and row[0] == hdr[0]:
            continue

        if label.startswith("Grand Total"):
            row = _fix_grand_total_engineering(hdr, row)
        elif "TỔNG ĐẦU TƯ MVP" in label:
            row = _fix_mvp_total_row(hdr, row)
        elif label.startswith("Tổng Engineering"):
            row = _fix_engineering_fee_total(hdr, row)
        elif label.startswith("Engineering MVP"):
            row = _enrich_engineering_mvp_row(hdr, row)
        elif label.startswith("M") and "-" in label[:4]:
            row = _enrich_milestone_amount(hdr, row)
        elif label.startswith("Phase "):
            row = _enrich_phase_cost(hdr, row)
        elif "daily rate" in hdr_joined and label and "vai trò" not in label.lower():
            row = _enrich_role_rate_row(hdr, row)

        row = [
            format_cell(row[i] if i < len(row) else "", hdr[i], label)
            for i in range(len(hdr))
        ]
        out.append(row)

    if "daily rate" in hdr_joined:
        _enrich_role_rate_subtotal(hdr, out)

    # Second pass: % Tổng for infra rows after engineering cost known
    if "cost (usd)" in hdr_joined:
        for i, row in enumerate(out[1:], 1):
            for j, h in enumerate(hdr):
                if is_excel_error(row[j]) or row[j].startswith("— (chưa"):
                    out[i][j] = sanitize_excel_error(row[j], h)

    return out


def normalize_all_tables_in_blocks(blocks: Iterable[dict]) -> None:
    for b in blocks:
        if b.get("type") == "table" and b.get("rows"):
            b["rows"] = normalize_table_rows(b["rows"])
