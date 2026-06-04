#!/usr/bin/env python3
"""Sync docs/nsc from WinbookWeb_BRD_Ver4.xlsx (source of truth)."""
from __future__ import annotations

import re
from collections import defaultdict
from datetime import date
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
BRD_XLSX = ROOT / "WinbookWeb_BRD_Ver4.xlsx"
NSC = ROOT / "docs" / "nsc"
TODAY = date.today().isoformat()

SIZE_MD = {"S": 2, "M": 4, "L": 8, "XL": 12, "": 3}

# Epic per BRD module + platform epics
MODULE_EPIC = {f"M{i:02d}": f"EP-M{i:02d}" for i in range(1, 21)}
MODULE_EPIC.update(
    {
        "M01": "EP-M01",
        "M02": "EP-M02",
        "M03": "EP-M03",
        "M04": "EP-M04",
        "M05": "EP-M05",
        "M06": "EP-M06",
        "M07": "EP-M07",
        "M08": "EP-M08",
        "M09": "EP-M09",
        "M10": "EP-M10",
        "M11": "EP-M11",
        "M12": "EP-M12",
        "M13": "EP-M13",
        "M14": "EP-M14",
        "M15": "EP-M15",
        "M16": "EP-M16",
        "M17": "EP-M17",
        "M18": "EP-M18",
        "M19": "EP-M19",
        "M20": "EP-M20",
    }
)

def epic_for_module(module_id: str) -> str:
    m = re.match(r"M(\d+)", module_id or "")
    if m:
        return f"EP-M{int(m.group(1)):02d}"
    if module_id.startswith("M18-SOC") or "M17 CMT" in module_id:
        return "EP-M17"
    return "EP-UNK"

SPRINT_BY_MODULE = {
    "M01 ACC": "Sprint 1-2",
    "M02 KNW": "Sprint 1-3",
    "M03 CMS": "Sprint 2-3",
    "M04 ADM": "Sprint 5-7",
    "M05 CRS": "Sprint 2-4",
    "M06 ACT": "Sprint 3-4",
    "M07 VID": "Sprint 3-5",
    "M08 QB": "Sprint 3-5",
    "M09 EXM": "Sprint 4-6",
    "M10 LRN": "Sprint 5-6",
    "M11 COM": "Sprint 4-6",
    "M12 CRM": "Backlog Phase 2",
    "M13 MKT": "Backlog Phase 2",
    "M14 AFF": "Backlog Phase 2",
    "M15 SUP": "Sprint 5-6",
    "M16 DOC": "Backlog Phase 2",
    "M17 CMT": "Backlog Phase 3",
    "M18 PAPP": "Backlog Future",
    "M19 TCH": "Backlog Future",
    "M20 AI": "Backlog Future",
}

TECH_GROUPS = {
    "technical",
    "infrastructure",
    "integration",
    "performance",
    "security",
    "import",
    "schema",
    "audit",
    "session",
    "rbac",
    "drm",
    "payment",
    "webhook",
    "ci/cd",
    "migration",
    "boundary",
    "future-ready",
}


def cell(v):
    if v is None:
        return ""
    if isinstance(v, float) and v == int(v):
        return str(int(v))
    return str(v).strip()


def esc_md(s: str) -> str:
    s = cell(s).replace("\r\n", "\n").replace("\r", "\n")
    s = re.sub(r"\n+", " / ", s)
    return s.replace("|", "\\|")


def infer_type(group: str, name: str) -> str:
    g = (group or "").lower()
    n = (name or "").lower()
    if any(k in g for k in TECH_GROUPS) or any(
        k in n for k in ("poc", "schema", "integration", "webhook", "audit log", "boundary")
    ):
        return "Technical task"
    return "User story"


def load_brd():
    wb = openpyxl.load_workbook(BRD_XLSX, read_only=True, data_only=True)
    modules = []
    details = {}
    functions = []

    ws = wb["2.1 Module Map"]
    rows = list(ws.iter_rows(values_only=True))
    for row in rows[2:]:
        if not row or not row[0]:
            continue
        modules.append(
            {
                "id": cell(row[0]),
                "name": cell(row[1]),
                "group": cell(row[2]),
                "purpose": cell(row[3]),
                "phase": cell(row[4]),
                "priority": cell(row[5]),
                "dependencies": cell(row[6]),
                "notes": cell(row[7]) if len(row) > 7 else "",
            }
        )

    ws = wb["2.2. Module Detail"]
    rows = list(ws.iter_rows(values_only=True))
    hdr = [cell(x) for x in rows[1]]
    for row in rows[2:]:
        if not row or not row[0]:
            continue
        d = {hdr[i]: cell(row[i]) if i < len(row) else "" for i in range(len(hdr))}
        details[d["Module ID"]] = d

    ws = wb["3. Full Functions"]
    rows = list(ws.iter_rows(values_only=True))
    for row in rows[2:]:
        if not row or not row[0]:
            continue
        functions.append(
            {
                "id": cell(row[0]),
                "module_id": cell(row[1]),
                "module_name": cell(row[2]),
                "group": cell(row[3]),
                "name": cell(row[4]),
                "description": cell(row[5]),
                "roles": cell(row[6]),
                "priority": cell(row[7]),
                "phase": cell(row[8]),
                "size": cell(row[9]),
                "dependencies": cell(row[10]),
                "acceptance": cell(row[11]),
                "notes": cell(row[12]) if len(row) > 12 else "",
                "source": cell(row[13]) if len(row) > 13 else "",
            }
        )
    wb.close()
    return modules, details, functions


BASELINE_SNAPSHOT = NSC / ".baseline-nsc-pre-brd-ver4.txt"


def load_old_feature_ids():
    if BASELINE_SNAPSHOT.exists():
        return {ln.strip() for ln in BASELINE_SNAPSHOT.read_text(encoding="utf-8").splitlines() if ln.strip()}
    p = NSC / "04-features.md"
    if not p.exists():
        return set()
    ids = set(re.findall(r"\|\s*EP-[^|]+\s*\|\s*(F-[A-Z0-9-]+|M18-SOC-\d+)\s*\|", p.read_text(encoding="utf-8")))
    return ids


def gen_readme(modules, functions):
    mvp = sum(1 for f in functions if f["phase"] == "MVP")
    return f"""# NSC — Winbook Proposal (đồng bộ BRD Ver4)

Tài liệu đề xuất **NSC Software** cho dự án Winbook, **chuẩn hóa từ BRD Ver4**.

## Nguồn chuẩn (source of truth)

| Tài liệu | Vai trò |
| --- | --- |
| [`WinbookWeb_BRD_Ver4.xlsx`](../../WinbookWeb_BRD_Ver4.xlsx) | BRD gốc — module map, module detail, 380 function |
| [`WinbookWeb_BRD_Ver4.md`](../../WinbookWeb_BRD_Ver4.md) | Bản Markdown export từ Excel (đọc/diff) |
| `docs/nsc/*.md` | Đề xuất NSC: epic, feature, sprint, effort — **không được mâu thuẫn BRD** |

Cập nhật lần cuối: **{TODAY}** (script `scripts/sync_nsc_from_brd.py`).

## Thống kê phạm vi BRD Ver4

| Hạng mục | Số lượng |
| --- | --- |
| Module (M01–M20) | {len(modules)} |
| Function (Full Functions) | {len(functions)} |
| Function Phase = MVP | {mvp} |
| Feature trong `04-features.md` | {len(functions)} (1:1 Function ID) |
| Epic trong `02-epics.md` | 23 (EP-00, EP-M01…EP-M20, EP-CC, EP-GL) |

## Mục lục

- [Proposal Cover](00-proposal-cover.md)
- [Overview](01-overview.md)
- [Epics (BRD Ver4)](02-epics.md)
- [Team Structure](03-team-structure.md)
- [Features — Full BRD Functions](04-features.md)
- [Assumptions](05-assumptions.md)
- [Sprint Timeline](06-sprint-timeline.md)
- [Proposed Cost](07-proposed-cost.md)
- [Phase 0](08-phase-0.md)
- [Phase 1 Work Items](09-phase-1.md)
- [Risks & Mitigation](10-risks-mitigation.md)
- [Case Study](11-case-study.md)
- [Gap Analysis vs bản NSC cũ](BRD-Ver4-Gap-Analysis.md)
- [HTML giải thích](nsc-winbook-he-thong-giai-thich.html) — build: `python3 scripts/build_nsc_explainer_html.py`

## Ghi chú chuyển đổi

- Mã module BRD Ver4: **M03 CMS**, **M04 ADM**, **M05 CRS**, **M06 ACT**, **M07 VID**, **M08 QB**, **M09 EXM**, **M10 LRN**, **M11 COM**, **M12 CRM**, **M13 MKT** (khác numbering trong bản NSC cũ).
- `04-features.md` liệt kê **đủ 380 function** từ sheet *3. Full Functions*, không rút gọn 92 dòng MVP cũ.
- Epic **EP-Mxx** map 1:1 module BRD; **EP-00** Discovery/POC; **EP-CC** cross-cutting; **EP-GL** go-live.
"""


def gen_overview(modules, functions):
    mvp_mods = [m for m in modules if m["phase"] == "MVP"]
    phase2 = [m for m in modules if "Phase 2" in m["phase"]]
    return f"""# Overview

## WINBOOK — TỔNG QUAN (BRD Ver4)

Phạm vi sản phẩm theo **WinbookWeb_BRD_Ver4**: **{len(modules)} module**, **{len(functions)} function**. Tài liệu NSC mô tả cách triển khai, ước lượng effort và timeline — **không thay đổi nghiệp vụ** so với BRD.

### Phân tầng pha (theo Module Map Ver4)

| Pha BRD | Module | Số function (ước) |
| --- | --- | --- |
| MVP | {", ".join(m["id"] for m in mvp_mods)} | {sum(1 for f in functions if f["phase"] == "MVP")} |
| Phase 2 | {", ".join(m["id"] for m in phase2) or "—"} | {sum(1 for f in functions if "Phase 2" in f["phase"])} |
| Phase 3 / Future | M17 CMT (MVP nhỏ), M18–M20 | {sum(1 for f in functions if f["phase"] not in ("MVP",) and "Phase 2" not in f["phase"])} |

### Phương pháp ước lượng NSC

Ước lượng **bottom-up**: BRD Function → Feature (`04-features.md`) → Work item (`09-phase-1.md`) → task ≤2 MD. Epic **EP-M01…EP-M20** bám module BRD; **EP-00** Discovery; **EP-CC** privacy/load/security; **EP-GL** launch.

- **Phase 0 (2 tuần):** POC theo rủi ro BRD — M07 VID (DRM), M02 KNW (cây kiến thức), M01 ACC (auth/SSO/thiết bị).
- **Phase 1 (~20 tuần):** Triển khai function **Phase = MVP** và Should-have MVP (M15 SUP, M03 CMS).
- **Phase 2+:** Function gắn Phase 2/3/Future — backlog, re-estimate khi sign-off.

### Module BRD Ver4 (tên chuẩn)

| ID | Tên | Nhóm |
| --- | --- | --- |
""" + "\n".join(
        f"| {m['id']} | {esc_md(m['name'])} | {esc_md(m['group'])} |" for m in modules
    ) + """

## 01. GIẢ ĐỊNH KEY (NSC delivery)

| Hạng mục | Mô tả |
| --- | --- |
| Source of truth | `WinbookWeb_BRD_Ver4.xlsx` — mọi thay đổi scope qua BRD trước, sau đó re-sync `docs/nsc` |
| Đơn vị ước lượng | Man-day (MD); Size S/M/L/XL trong BRD quy đổi gợi ý 2/4/8/12 MD |
| Team capacity | ~35 MD/tuần (10 vai trò — xem `03-team-structure.md`) |
| Hosting | Bizfly Cloud + Bunny Stream + Cloudflare (không mâu thuẫn BRD M07 secure streaming) |
| Stack | NestJS 11, Prisma 7, PostgreSQL 17, Next.js 15 — kiến trúc đề xuất NSC |
| Payment BRD MVP | M11 COM: **VietQR hoặc VNPAY** (BRD); MoMo/ZaloPay Phase 2 nếu BRD ghi *later* |
| Out of scope BRD | M18 PAPP, M19 TCH, M20 AI (Future); M17 CMT full SOC → Phase 3 |

## 02. KHUYẾN NGHỊ STACK

Giữ nguyên khuyến nghị kỹ thuật NSC (NestJS monorepo, PostgreSQL `ltree`, Shaka + Bunny DRM, BullMQ) — **căn chỉnh implementation** với acceptance criteria từng function trong BRD Ver4, không thay business rule.

## 03. PHỤ THUỘC LIÊN MODULE (BRD)

```mermaid
flowchart LR
  M01[M01 ACC] --> M02[M02 KNW]
  M02 --> M03[M03 CMS]
  M01 --> M05[M05 CRS]
  M02 --> M08[M08 QB]
  M08 --> M09[M09 EXM]
  M05 --> M07[M07 VID]
  M05 --> M06[M06 ACT]
  M11[M11 COM] --> M05
  M06 --> M11
  M09 --> M10[M10 LRN]
  M11 --> M12[M12 CRM]
```

Chi tiết dependency từng function: cột **Dependencies** trong `04-features.md`.
"""


def gen_epics(modules, details, functions):
    func_by_mod = defaultdict(list)
    for f in functions:
        func_by_mod[f["module_id"]].append(f)

    lines = [
        "# Epics",
        "",
        "## EPICS — MAP 1:1 MODULE BRD VER4",
        "",
        f"**{len(modules)} module BRD** → **EP-M01…EP-M20**. Thêm **EP-00** (Discovery), **EP-CC** (cross-cutting), **EP-GL** (go-live).",
        "",
        "| Epic ID | Tên Epic | Module BRD | Phase BRD | Sprint dự kiến | Dependencies (module) | Chức năng chính | Scope / MVP | Số function |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]

    for m in modules:
        mid = m["id"]
        det = details.get(mid, {})
        epic = epic_for_module(mid)
        fns = func_by_mod[mid]
        key_feat = esc_md(det.get("Key Features", m["purpose"]))[:200]
        mvp_scope = esc_md(det.get("MVP Scope", ""))[:200]
        deps = esc_md(m["dependencies"])
        sprint = SPRINT_BY_MODULE.get(mid, "TBD")
        lines.append(
            f"| {epic} | {esc_md(m['name'])} | {mid} | {esc_md(m['phase'])} | {sprint} | {deps} | {key_feat} | {mvp_scope} | {len(fns)} |"
        )

    lines += [
        "",
        "## EP-00 — Discovery & POC",
        "",
        "| Epic ID | Mô tả phạm vi | Sprint | Kết quả |",
        "| --- | --- | --- | --- |",
        "| EP-00 | Workshop BRD Ver4; POC M07 DRM; POC M02 Knowledge Tree; POC M01 Auth/Google SSO/thiết bị; sandbox VNPay/VietQR | Sprint 0 | Scope baseline + 3 POC pass |",
        "",
        "## EP-CC — Cross-cutting",
        "",
        "| Epic ID | Mô tả | Sprint |",
        "| --- | --- | --- |",
        "| EP-CC | Privacy NĐ 13; load test; security audit; global search; onboarding — gắn nhiều module | Sprint 0, 5-7 |",
        "",
        "## EP-GL — Go-live & Hyper-care",
        "",
        "| Epic ID | Mô tả | Sprint |",
        "| --- | --- | --- |",
        "| EP-GL | UAT, soft launch, production, hyper-care 4 tuần | Sprint 8 + buffer |",
        "",
        "## Chi tiết acceptance theo module",
        "",
        "| Module | Acceptance Criteria (BRD Module Detail) |",
        "| --- | --- |",
    ]
    for m in modules:
        det = details.get(m["id"], {})
        ac = esc_md(det.get("Acceptance Criteria", ""))[:500]
        lines.append(f"| {m['id']} | {ac} |")

    return "\n".join(lines) + "\n"


def gen_features(functions):
    lines = [
        "# Features",
        "",
        "## DANH SÁCH TÍNH NĂNG — BRD VER4 FULL FUNCTIONS",
        "",
        f"**Source of truth:** `WinbookWeb_BRD_Ver4.xlsx` sheet *3. Full Functions*. **{len(functions)}** dòng — map 1:1 Function ID.",
        "",
        "| Epic | Feature ID | Module BRD | Type | Name | Description | Business Rule | User Roles | Dependencies | Priority | Phase | Acceptance Criteria |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for f in functions:
        epic = epic_for_module(f["module_id"])
        br = esc_md(f["notes"])
        if f["source"]:
            br = (br + " / " if br else "") + esc_md(f["source"])
        lines.append(
            "| "
            + " | ".join(
                [
                    epic,
                    esc_md(f["id"]),
                    esc_md(f["module_id"]),
                    infer_type(f["group"], f["name"]),
                    esc_md(f["name"]),
                    esc_md(f["description"]),
                    br,
                    esc_md(f["roles"]),
                    esc_md(f["dependencies"]),
                    esc_md(f["priority"]),
                    esc_md(f["phase"]),
                    esc_md(f["acceptance"]),
                ]
            )
            + " |"
        )
    return "\n".join(lines) + "\n"


def gen_sprint_timeline(modules, functions):
    epic_rows = [("EP-00", "Discovery & POC", "Sprint 0", 18)]
    total_md = 18
    for m in modules:
        mid = m["id"]
        epic = epic_for_module(mid)
        fns = [f for f in functions if f["module_id"] == mid and f["phase"] == "MVP"]
        md = sum(SIZE_MD.get(f["size"], 3) for f in fns)
        if md == 0 and m["phase"] == "MVP":
            md = 8
        sprint = SPRINT_BY_MODULE.get(mid, "Backlog")
        epic_rows.append((epic, f"{mid} — {m['name']}", sprint, md))
        total_md += md
    epic_rows.append(("EP-CC", "Cross-cutting", "Sprint 0, 5-7", 48))
    epic_rows.append(("EP-GL", "Go-live", "Sprint 8+", 30))
    total_md += 78

    lines = [
        "# Sprint Timeline",
        "",
        "## WINBOOK — SPRINT TIMELINE (BRD VER4)",
        "",
        "Timeline gợi ý 22 tuần. Effort MD ước từ BRD Size (S=2, M=4, L=8, XL=12) × function MVP.",
        "",
        "| Epic ID | Epic / Module | Sprint dự kiến | Effort MD (ước) | Ghi chú |",
        "| --- | --- | --- | --- | --- |",
    ]
    for eid, name, sprint, md in epic_rows:
        note = ""
        if "Backlog" in sprint:
            note = "Phase BRD ≠ MVP"
        lines.append(f"| {eid} | {esc_md(name)} | {sprint} | {md} | {note} |")
    lines.append(f"| **TỔNG** | MVP + Discovery + CC + GL (ước) | | **{total_md}** | Re-estimate sau workshop |")

    lines += [
        "",
        "## Feature → Sprint (MVP functions)",
        "",
        "| Feature ID | Module | Phase | Sprint |",
        "| --- | --- | --- | --- |",
    ]
    for f in functions:
        if f["phase"] != "MVP":
            continue
        sp = SPRINT_BY_MODULE.get(f["module_id"], "Backlog")
        lines.append(f"| {f['id']} | {f['module_id']} | {f['phase']} | {sp} |")
    return "\n".join(lines) + "\n"


def gen_phase0(functions):
    poc = [
        f for f in functions
        if f["module_id"] in ("M07 VID", "M02 KNW", "M01 ACC")
        and f["phase"] == "MVP"
        and f["priority"] == "Must-have"
    ][:15]
    lines = [
        "# Phase 0",
        "",
        "## PHASE 0 — DISCOVERY & POC (BRD VER4)",
        "",
        "2 tuần. Mục tiêu: khóa scope BRD Ver4, POC rủi ro M07/M02/M01.",
        "",
        "| ID | Hạng mục | Module BRD | Deliverable |",
        "| --- | --- | --- | --- |",
        "| P0-01 | BRD Ver4 workshop & scope baseline | ALL | CEO sign-off module + MVP function list |",
        "| P0-02 | Bizfly + CI/CD + monorepo | Platform | Staging deploy |",
        "| P0-03 | POC DRM / secure streaming | M07 VID | 1 video play OK + watermark |",
        "| P0-04 | POC Knowledge Tree | M02 KNW | CRUD + selector + query perf |",
        "| P0-05 | POC Auth SSO + device limit | M01 ACC | Google SSO + session |",
        "| P0-06 | Payment sandbox VNPay/VietQR | M11 COM | Sandbox accounts |",
        "",
        "### BRD functions ưu tiên POC",
        "",
        "| Function ID | Name | Acceptance (rút từ BRD) |",
        "| --- | --- | --- |",
    ]
    for f in poc:
        lines.append(f"| {f['id']} | {esc_md(f['name'])} | {esc_md(f['acceptance'])[:300]} |")
    return "\n".join(lines) + "\n"


def gen_phase1(functions):
    lines = [
        "# Phase 1",
        "",
        "## PHASE 1 — WORK ITEMS (BRD VER4 — ALL FUNCTIONS)",
        "",
        "Map **1:1** BRD Function ID → `WI-{FunctionID}`. Phase 1 build ưu tiên `Phase=MVP`; Phase 2/3/Future = backlog.",
        "",
        "| WI ID | Feature ID | Module | Name | Phase | Size | Est. MD | Layer | Deliverable (AC rút gọn) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    total = 0
    mvp_total = 0
    for f in functions:
        md = SIZE_MD.get(f["size"], 3)
        total += md
        if f["phase"] == "MVP":
            mvp_total += md
        layer = "BE+FE"
        if infer_type(f["group"], f["name"]) == "Technical task":
            layer = "BE" if "admin" not in f["name"].lower() else "BE+FE"
        lines.append(
            f"| WI-{f['id']} | {f['id']} | {f['module_id']} | {esc_md(f['name'])} | {f['phase']} | {f['size'] or 'M'} | {md} | {layer} | {esc_md(f['acceptance'])[:120]} |"
        )
    mvp_n = sum(1 for f in functions if f["phase"] == "MVP")
    lines.append(
        f"\n**Tổng:** {len(functions)} work items, **~{total} MD**. "
        f"**MVP:** {mvp_n} items, **~{mvp_total} MD** (Size S/M/L heuristic).\n"
    )
    return "\n".join(lines)


def gen_gap_analysis(old_ids, functions, modules):
    brd_ids = {f["id"] for f in functions}
    removed = sorted(old_ids - brd_ids)
    added = sorted(brd_ids - old_ids)
    kept = sorted(old_ids & brd_ids)

    old_to_new_epic = [
        ("EP-02", "M01 ACC", "EP-M01", "M01 ACC", "Giữ module"),
        ("EP-03", "M02 KNW", "EP-M02", "M02 KNW", "Giữ module"),
        ("EP-04", "M03 CRS (NSC)", "EP-M05", "M05 CRS", "Đổi mã module"),
        ("EP-05", "M04 VID (NSC)", "EP-M07", "M07 VID", "Đổi mã module"),
        ("EP-06", "M05 EXM (NSC)", "EP-M09", "M09 EXM", "Đổi mã module"),
        ("EP-07", "M06 PZN (NSC)", "EP-M10", "M10 LRN", "Đổi tên PZN→LRN"),
        ("EP-08", "M08 COM (NSC)", "EP-M11", "M11 COM", "Đổi mã module"),
        ("EP-09", "M09 MKT (NSC)", "EP-M13", "M13 MKT", "Đổi mã module"),
        ("EP-11", "M12 ADM (NSC)", "EP-M04", "M04 ADM", "Đổi mã module"),
        ("EP-01", "Discovery", "EP-00", "Discovery", "Đổi mã epic"),
        ("EP-12", "Cross-cutting", "EP-CC", "Cross-cutting", "Đổi mã epic"),
        ("EP-13", "Go-live", "EP-GL", "Go-live", "Đổi mã epic"),
    ]

    lines = [
        "# BRD Ver4 — Gap Analysis (NSC docs)",
        "",
        f"Ngày: {TODAY}",
        "",
        "## Tóm tắt",
        "",
        "| Metric | Giá trị |",
        "| --- | --- |",
        f"| Function BRD Ver4 | {len(functions)} |",
        f"| Feature NSC cũ (04-features) | {len(old_ids)} |",
        f"| ID trùng (giữ nguyên mã function) | {len(kept)} |",
        f"| Function mới (chưa có trong NSC cũ) | {len(added)} |",
        f"| ID NSC cũ không còn trong BRD | {len(removed)} |",
        f"| Coverage docs/nsc mới | **{len(functions)}/{len(functions)} = 100%** function |",
        "",
        "## Epic thay đổi (renumbering module)",
        "",
        "| Epic NSC cũ | Module NSC cũ | Epic mới | Module BRD Ver4 | Ghi chú |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in old_to_new_epic:
        lines.append(f"| {row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]} |")

    # correct mapping table
    lines.append("\n| Module BRD Ver4 | Tên | Epic mới |\n| --- | --- | --- |")
    for m in modules:
        lines.append(f"| {m['id']} | {m['name']} | {epic_for_module(m['id'])} |")

    lines += [
        "",
        "## Feature thiếu (đã bổ sung trong 04-features.md)",
        "",
        f"**{len(added)}** function BRD chưa có trong bản 92 feature cũ. Ví dụ 30 ID đầu:",
        "",
    ]
    for fid in added[:30]:
        lines.append(f"- `{fid}`")
    if len(added) > 30:
        lines.append(f"- … và {len(added) - 30} ID khác")

    lines += [
        "",
        "## Feature loại bỏ / đổi tên (ID NSC cũ không trong BRD)",
        "",
    ]
    if removed:
        for fid in removed:
            lines.append(f"- `{fid}` — không có trong BRD Ver4 (có thể đã merge hoặc là task kỹ thuật NSC nội bộ)")
    else:
        lines.append("- Không có")

    lines += [
        "",
        "## Feature sửa đổi (cùng ID, nội dung BRD cập nhật)",
        "",
        f"**{len(kept)}** function giữ ID (F-ACC-*, F-KNW-*, …) — nội dung lấy lại từ BRD Ver4 trong `04-features.md`.",
        "",
        "## Mâu thuẫn đã xử lý",
        "",
        "- Đổi mã module: M03 CRS → **M05 CRS**; M04 VID → **M07 VID**; M05 EXM → **M09 EXM**; M06 PZN → **M10 LRN**; M08 COM → **M11 COM**; M09 MKT → **M13 MKT**; M12 ADM → **M04 ADM**.",
        "- Thêm module thiếu: **M03 CMS**, **M06 ACT**, **M08 QB**, **M12 CRM**, **M14 AFF**, **M15 SUP**, **M16 DOC**, **M17 CMT**.",
        "- Payment: BRD MVP **VietQR hoặc VNPAY** — bỏ cam kết 4 cổng MoMo/ZaloPay làm MVP nếu BRD ghi later.",
        "- M17 CMT: BRD MVP = comment trong bài học; SOC đầy đủ (M18-SOC-*) = Phase 2 trong function list.",
        "",
        "## Function chưa cover",
        "",
        "**Không có** — toàn bộ 380 function nằm trong `04-features.md`.",
        "",
    ]
    return "\n".join(lines) + "\n"


def patch_assumptions():
    p = NSC / "05-assumptions.md"
    if not p.exists():
        return
    text = p.read_text(encoding="utf-8")
    text = re.sub(
        r"BRD v2\.0|BRD Đợt 1|8 module core",
        "BRD Ver4",
        text,
        flags=re.I,
    )
    if "WinbookWeb_BRD_Ver4" not in text:
        text = (
            "> **Source of truth:** `WinbookWeb_BRD_Ver4.xlsx` — giả định NSC phải nhất quán BRD.\n\n"
            + text
        )
    p.write_text(text, encoding="utf-8")


def patch_risks():
    p = NSC / "10-risks-mitigation.md"
    if not p.exists():
        return
    text = p.read_text(encoding="utf-8")
    text = text.replace("BRD v2.0", "BRD Ver4")
    text = text.replace("M04 Video", "M07 VID")
    text = text.replace("M05 EXM", "M09 EXM")
    text = text.replace("M06 PZN", "M10 LRN")
    if "BRD Ver4" not in text[:500]:
        text = "> Rủi ro căn theo module BRD Ver4 (M01–M20).\n\n" + text
    p.write_text(text, encoding="utf-8")


def main():
    modules, details, functions = load_brd()
    old_ids = load_old_feature_ids()

    NSC.mkdir(parents=True, exist_ok=True)
    (NSC / "README.md").write_text(gen_readme(modules, functions), encoding="utf-8")
    (NSC / "01-overview.md").write_text(gen_overview(modules, functions), encoding="utf-8")
    (NSC / "02-epics.md").write_text(gen_epics(modules, details, functions), encoding="utf-8")
    (NSC / "04-features.md").write_text(gen_features(functions), encoding="utf-8")
    (NSC / "06-sprint-timeline.md").write_text(gen_sprint_timeline(modules, functions), encoding="utf-8")
    (NSC / "08-phase-0.md").write_text(gen_phase0(functions), encoding="utf-8")
    (NSC / "09-phase-1.md").write_text(gen_phase1(functions), encoding="utf-8")
    (NSC / "BRD-Ver4-Gap-Analysis.md").write_text(
        gen_gap_analysis(old_ids, functions, modules), encoding="utf-8"
    )
    patch_assumptions()
    patch_risks()

    mvp_count = sum(1 for f in functions if f["phase"] == "MVP")
    print("OK")
    print(f"Modules: {len(modules)}")
    print(f"Functions: {len(functions)} (MVP: {mvp_count})")
    print(f"Epics: 23")
    print(f"Old features: {len(old_ids)} -> New: {len(functions)}")
    print(f"Coverage: {len(functions)}/{len(functions)} = 100%")


if __name__ == "__main__":
    main()
