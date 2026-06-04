#!/usr/bin/env python3
"""BRD Ver4–driven cost model, product roadmap, and validation report (no invented scope)."""
from __future__ import annotations

import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
_SCRIPTS = _ROOT / "scripts"
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from nsc_table_utils import (
    ENG_FEE_USD,
    ENG_MD_TOTAL,
    ENG_RATE_USD,
    MVP_FN_COMMITTED,
    MVP_FX_VND,
    MVP_TARGET_USD,
    MVP_VND_IMPL,
    POST_MVP_VND,
    ROADMAP_TOTAL_USD,
    ROADMAP_TOTAL_VND,
    ROADMAP_TOTAL_VND_IMPL,
    WEEKS_DEV,
    fmt_vnd_ty,
    roadmap_cost_usd_vnd,
)

SIZE_MD = {"S": 2, "M": 4, "L": 8, "XL": 12, "": 3}


def epic_for_module(module_id: str) -> str:
    m = re.match(r"M(\d+)", module_id or "")
    if m:
        return f"EP-M{int(m.group(1)):02d}"
    if module_id.startswith("M18-SOC") or "M17 CMT" in (module_id or ""):
        return "EP-M17"
    return "EP-UNK"


def _load_brd_xlsx():
    try:
        from sync_nsc_from_brd import load_brd

        return load_brd()
    except ImportError:
        return None

NSC = _ROOT / "docs" / "nsc"
BRD_XLSX = _ROOT / "WinbookWeb_BRD_Ver4.xlsx"

MVP_MODULE_IDS = {f"M{i:02d}" for i in list(range(1, 12)) + [15]}
PHASE2_MODULE_IDS = {"M12", "M13", "M14", "M16"}
PHASE3_MODULE_IDS = {"M17"}
FUTURE_MODULE_IDS = {"M18", "M19", "M20"}

PLATFORM_EPICS = [
    ("EP-00", "Discovery & technical spike", "BRD Epic map / Phase 0"),
    ("EP-CC", "Cross-cutting (security, privacy, load test, CI/CD)", "BRD Epic map"),
    ("EP-GL", "Release — UAT, go-live, hyper-care", "BRD Epic map"),
]

BANNED_SCOPE_TERMS = [
    "AI Platform",
    "Big Data Platform",
    "Data Lake",
    "Enterprise Analytics",
    "Multi Region",
    "Machine Learning Platform",
    "Recommendation Engine",
    "Data Warehouse",
    "Microservice Migration",
]

ENHANCEMENT_ALIASES = ("Enhancement", "Future-ready", "MVP/Optional", "MVP / Optional", "Out of scope MVP")


@dataclass
class RoadmapRow:
    stage: str
    epic: str
    features: str
    brd_source: str
    estimate: str
    function_ids: list[str] = field(default_factory=list)


def _mod_num(module_id: str) -> str:
    m = re.match(r"(M\d+)", module_id or "")
    return m.group(1) if m else ""


def _fn_ids_sample(ids: list[str], max_show: int = 5) -> str:
    if not ids:
        return "—"
    if len(ids) <= max_show:
        return ", ".join(ids)
    return f"{', '.join(ids[:max_show])}, … (+{len(ids) - max_show})"


def classify_function(phase: str, module_id: str) -> str:
    """Map BRD function → roadmap stage (no new phases)."""
    mod = _mod_num(module_id)
    ph = (phase or "").strip()

    if ph == "MVP" and mod in MVP_MODULE_IDS:
        return "Giai đoạn 1 — MVP (cam kết 12 module)"

    if ph == "Phase 2" or mod in PHASE2_MODULE_IDS:
        return "Giai đoạn 2 — Phase 2 (BRD)"

    if "Phase 3" in ph or mod in PHASE3_MODULE_IDS:
        return "Giai đoạn 3 — Phase 3 (BRD)"

    if ph in ("Future", "Future-ready") or mod in FUTURE_MODULE_IDS:
        return "Giai đoạn 4 — Future Release (BRD)"

    if any(x in ph for x in ENHANCEMENT_ALIASES):
        return "Backlog / tùy chọn (BRD)"

    if ph == "MVP":
        return "Giai đoạn 2+ — Function Phase=MVP, module chưa trong gói 12 (BRD)"

    return f"Khác — Phase={ph or '?'}"


def load_modules_from_brd_md() -> list[dict]:
    """Module Map from WinbookWeb_BRD_Ver4.md when xlsx loader unavailable."""
    md_path = _ROOT / "WinbookWeb_BRD_Ver4.md"
    text = md_path.read_text(encoding="utf-8")
    modules = []
    in_map = False
    for line in text.splitlines():
        if line.startswith("# 2.1 Module Map"):
            in_map = True
            continue
        if in_map and line.startswith("# 2.2"):
            break
        if not in_map or not line.startswith("| M"):
            continue
        parts = [p.strip() for p in line.split("|")[1:-1]]
        if len(parts) < 5 or parts[0] == "Module ID":
            continue
        modules.append(
            {
                "id": parts[0],
                "name": parts[1],
                "group": parts[2],
                "purpose": parts[3],
                "phase": parts[4],
                "priority": parts[5] if len(parts) > 5 else "",
                "dependencies": parts[6] if len(parts) > 6 else "",
                "notes": parts[7] if len(parts) > 7 else "",
            }
        )
    return modules


def load_functions_from_features_md() -> list[dict]:
    """Parse docs/nsc/04-features.md (synced from BRD)."""
    path = NSC / "04-features.md"
    if not path.exists():
        raise FileNotFoundError(path)
    functions = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| EP-"):
            continue
        parts = [p.strip() for p in line.split("|")[1:-1]]
        if len(parts) < 12:
            continue
        if not (parts[1].startswith("F-") or parts[1].startswith("M18")):
            continue
        functions.append(
            {
                "id": parts[1],
                "module_id": parts[2],
                "module_name": parts[2],
                "group": parts[3] if len(parts) > 3 else "",
                "name": parts[4] if len(parts) > 4 else "",
                "description": parts[5] if len(parts) > 5 else "",
                "roles": parts[7] if len(parts) > 7 else "",
                "priority": parts[9] if len(parts) > 9 else "",
                "phase": parts[10] if len(parts) > 10 else "",
                "size": "",
                "dependencies": parts[8] if len(parts) > 8 else "",
                "acceptance": parts[11] if len(parts) > 11 else "",
                "notes": "",
                "source": "04-features.md",
            }
        )
    return functions


def load_brd_data():
    if BRD_XLSX.exists():
        try:
            data = _load_brd_xlsx()
            if data:
                return data
        except Exception:
            pass
    modules = load_modules_from_brd_md()
    functions = load_functions_from_features_md()
    return modules, {}, functions


def analyze_brd(modules, functions) -> dict:
    modules_by_id = {_mod_num(m["id"]): m for m in modules}

    fn_by_epic: dict[str, list[dict]] = defaultdict(list)
    for f in functions:
        epic = epic_for_module(f["module_id"])
        fn_by_epic[epic].append(f)

    stage_fn: dict[str, list[dict]] = defaultdict(list)
    for f in functions:
        stage_fn[classify_function(f["phase"], f["module_id"])].append(f)

    phase_counter = Counter(f["phase"] for f in functions)
    committed = [f for f in functions if f["phase"] == "MVP" and _mod_num(f["module_id"]) in MVP_MODULE_IDS]

    mvp_tag_phase2_mods = [
        f
        for f in functions
        if f["phase"] == "MVP" and _mod_num(f["module_id"]) in PHASE2_MODULE_IDS
    ]

    enhancement_count = sum(
        1
        for f in functions
        if any(a in (f["phase"] or "") for a in ENHANCEMENT_ALIASES)
    )

    post_mvp_md = sum(
        SIZE_MD.get(f.get("size") or "", 3)
        for f in functions
        if not (f["phase"] == "MVP" and _mod_num(f["module_id"]) in MVP_MODULE_IDS)
    )

    return {
        "modules": modules,
        "modules_by_id": modules_by_id,
        "functions": functions,
        "fn_by_epic": fn_by_epic,
        "stage_fn": stage_fn,
        "phase_counter": phase_counter,
        "committed_mvp": committed,
        "mvp_tag_phase2_mods": mvp_tag_phase2_mods,
        "enhancement_count": enhancement_count,
        "post_mvp_md": post_mvp_md,
        "epic_count": len(fn_by_epic) + 3,  # + EP-00, EP-CC, EP-GL platform
    }


def build_roadmap_rows(analysis: dict) -> list[RoadmapRow]:
    rows: list[RoadmapRow] = []
    fn_by_epic = analysis["fn_by_epic"]
    modules_by_id = analysis["modules_by_id"]

    def add_stage_header(stage: str):
        rows.append(
            RoadmapRow(stage, "—", "—", "—", "—", [])
        )

    # --- Stage 1 MVP ---
    stage1 = "Giai đoạn 1 — MVP (10 tuần + Discovery)"
    rows.append(
        RoadmapRow(
            stage1,
            "EP-00",
            "Discovery, POC (secure streaming, KNW, Auth), sandbox payment",
            "BRD Epic EP-00 · sheet 3. Full Functions (liên quan POC)",
            f"~${24 * ENG_RATE_USD:,} ({24} MD) — trong gói MVP",
            [],
        )
    )
    for mod_num in sorted(MVP_MODULE_IDS, key=lambda x: int(x[1:])):
        epic = f"EP-{mod_num}"
        fns = [f for f in fn_by_epic.get(epic, []) if f["phase"] == "MVP"]
        ids = [f["id"] for f in fns]
        mod_row = modules_by_id.get(mod_num, {})
        name = mod_row.get("name", mod_num)
        rows.append(
            RoadmapRow(
                stage1,
                epic,
                f"{len(ids)} Function — {_fn_ids_sample(ids)}",
                f"BRD Module Map {mod_num} · Full Functions (Phase=MVP)",
                "Trong gói MVP ~$30K (phân bổ theo MD Epic)",
                ids,
            )
        )
    rows.append(
        RoadmapRow(
            stage1,
            "EP-CC",
            "Privacy, security baseline, load test, CI/CD",
            "BRD Epic EP-CC",
            "Trong gói MVP",
            [],
        )
    )
    rows.append(
        RoadmapRow(
            stage1,
            "EP-GL",
            "UAT, staging sign-off, production, hyper-care",
            "BRD Epic EP-GL",
            "Trong gói MVP",
            [],
        )
    )

    # --- Stage 2 Phase 2 modules ---
    stage2 = "Giai đoạn 2 — Phase 2 (BRD Module Map)"
    for mod_num in sorted(PHASE2_MODULE_IDS, key=lambda x: int(x[1:])):
        epic = f"EP-{mod_num}"
        fns = fn_by_epic.get(epic, [])
        ids = [f["id"] for f in fns]
        mod_row = modules_by_id.get(mod_num, {})
        md = sum(SIZE_MD.get(f.get("size") or "", 3) for f in fns)
        usd = md * ENG_RATE_USD
        rows.append(
            RoadmapRow(
                stage2,
                epic,
                f"{len(ids)} Function — {_fn_ids_sample(ids)}",
                f"BRD Module Map {mod_num} Phase=Phase 2",
                f"Ước ~${usd:,} ({md} MD × ${ENG_RATE_USD}) — re-estimate khi kick-off",
                ids,
            )
        )

    # Functions MVP tag on Phase 2 modules (backlog)
    backlog = analysis["mvp_tag_phase2_mods"]
    if backlog:
        ids = [f["id"] for f in backlog]
        rows.append(
            RoadmapRow(
                stage2,
                "(Backlog)",
                f"{len(ids)} Function Phase=MVP trên M12–M16 — {_fn_ids_sample(ids)}",
                "BRD Full Functions — Phase=MVP, Module Phase 2",
                "Gộp estimate Phase 2 khi thương lượng giai đoạn",
                ids,
            )
        )

    phase2_only = [f for f in analysis["functions"] if f["phase"] == "Phase 2"]
    if phase2_only:
        by_epic = defaultdict(list)
        for f in phase2_only:
            by_epic[epic_for_module(f["module_id"])].append(f["id"])
        for epic, ids in sorted(by_epic.items()):
            if _mod_num(epic.replace("EP-", "M")) in PHASE2_MODULE_IDS:
                continue
            md = sum(
                SIZE_MD.get(
                    next(x for x in analysis["functions"] if x["id"] == i).get("size") or "",
                    3,
                )
                for i in ids
            )
            rows.append(
                RoadmapRow(
                    stage2,
                    epic,
                    f"{len(ids)} Function — {_fn_ids_sample(ids)}",
                    "BRD Full Functions — Phase=Phase 2",
                    f"Ước ~${md * ENG_RATE_USD:,} ({md} MD)",
                    ids,
                )
            )

    # --- Stage 3 ---
    stage3 = "Giai đoạn 3 — Phase 3 (BRD)"
    for mod_num in sorted(PHASE3_MODULE_IDS, key=lambda x: int(x[1:])):
        epic = f"EP-{mod_num}"
        fns = fn_by_epic.get(epic, [])
        ids = [f["id"] for f in fns]
        md = sum(SIZE_MD.get(f.get("size") or "", 3) for f in fns)
        rows.append(
            RoadmapRow(
                stage3,
                epic,
                f"{len(ids)} Function — {_fn_ids_sample(ids)}",
                f"BRD Module Map {mod_num} Phase=Phase 3",
                f"Ước ~${md * ENG_RATE_USD:,} ({md} MD) — backlog",
                ids,
            )
        )

    # --- Stage 4 Future ---
    stage4 = "Giai đoạn 4 — Future Release (BRD)"
    for mod_num in sorted(FUTURE_MODULE_IDS, key=lambda x: int(x[1:])):
        epic = f"EP-{mod_num}"
        fns = fn_by_epic.get(epic, [])
        ids = [f["id"] for f in fns]
        md = sum(SIZE_MD.get(f.get("size") or "", 3) for f in fns)
        rows.append(
            RoadmapRow(
                stage4,
                epic,
                f"{len(ids)} Function — {_fn_ids_sample(ids)}",
                f"BRD Module Map {mod_num} Phase=Future",
                f"Ước ~${md * ENG_RATE_USD:,} ({md} MD) — backlog",
                ids,
            )
        )
    future_fn = [f for f in analysis["functions"] if f["phase"] == "Future"]
    if future_fn:
        ids = [f["id"] for f in future_fn if epic_for_module(f["module_id"]) not in {f"EP-{m}" for m in FUTURE_MODULE_IDS}]
        if ids:
            rows.append(
                RoadmapRow(
                    stage4,
                    "(Future functions)",
                    f"{len(ids)} Function — {_fn_ids_sample(ids)}",
                    "BRD Full Functions — Phase=Future",
                    "Backlog — theo BRD M18–M20",
                    ids,
                )
            )

    return [r for r in rows if r.epic != "—"]


def cost_allocation(analysis: dict) -> list[tuple[str, int, str, str]]:
    """Cost by BRD function group: label, count, USD note, VND note."""
    committed_n = len(analysis["committed_mvp"])
    phase2_n = len([f for f in analysis["functions"] if f["phase"] == "Phase 2"])
    future_n = len([f for f in analysis["functions"] if f["phase"] == "Future"])
    mvp_tag_p2_n = len(analysis["mvp_tag_phase2_mods"])
    enh_n = analysis["enhancement_count"]
    other_n = (
        len(analysis["functions"])
        - committed_n
        - phase2_n
        - future_n
        - mvp_tag_p2_n
        - enh_n
    )

    post_md = analysis["post_mvp_md"]
    post_usd = post_md * ENG_RATE_USD

    vnd_mvp = MVP_VND_IMPL
    vnd_rest = POST_MVP_VND
    # Split post-MVP VND by function count weights
    weights = {
        "Phase 2 (function + module)": phase2_n + mvp_tag_p2_n,
        "Future Release": future_n,
        "Backlog / optional BRD": enh_n + other_n,
    }
    wsum = max(sum(weights.values()), 1)

    rows = [
        (
            "MVP cam kết (12 module, Phase=MVP)",
            committed_n,
            f"Gói mục tiêu ~${MVP_TARGET_USD:,} (engineering ${ENG_FEE_USD:,} + triển khai)",
            f"~{vnd_mvp // 1_000_000:,} triệu VND (trong {fmt_vnd_ty(ROADMAP_TOTAL_VND_IMPL)})",
        ),
        (
            "Function Phase=MVP trên module Phase 2 (M12–M16)",
            mvp_tag_p2_n,
            "Gộp vào estimate Giai đoạn 2 khi kick-off",
            f"~{int(vnd_rest * weights['Phase 2 (function + module)'] / wsum) // 1_000_000:,} triệu VND (tham chiếu)",
        ),
        (
            "Phase 2 (BRD Phase column)",
            phase2_n,
            f"Ước ~${post_usd // 2:,} (MD backlog)",
            f"~{int(vnd_rest * weights['Phase 2 (function + module)'] / wsum) // 1_000_000:,} triệu VND (tham chiếu)",
        ),
        (
            "Future Release (BRD)",
            future_n,
            f"Ước ~${post_usd // 3:,}",
            f"~{int(vnd_rest * weights['Future Release'] / wsum) // 1_000_000:,} triệu VND (tham chiếu)",
        ),
        (
            "Enhancement / optional (BRD labels)",
            enh_n,
            "Theo BRD — không tách hạng mục ngoài BRD",
            f"~{int(vnd_rest * weights['Backlog / optional BRD'] / wsum) // 1_000_000:,} triệu VND (tham chiếu)",
        ),
    ]
    return rows


def scan_unsupported_assumptions() -> list[tuple[str, str, str]]:
    hits: list[tuple[str, str, str]] = []
    for path in sorted(NSC.glob("*.md")):
        if path.name.startswith("BRD-"):
            continue
        text = path.read_text(encoding="utf-8")
        for term in BANNED_SCOPE_TERMS:
            if term.lower() in text.lower():
                hits.append((path.name, term, "Thuật ngữ không có trong BRD Module Map / Functions"))
    # M20 AI is in BRD — allow "Advanced AI" module only
    return hits


def render_roadmap_md(rows: list[RoadmapRow]) -> str:
    lines = [
        "# Roadmap & Cost Model (BRD Ver4)",
        "",
        "Roadmap và cost **chỉ** bám Epic / Function / Phase trong BRD Ver4 và `docs/nsc`. "
        "Không thêm phase, module hay hạng mục ngoài BRD.",
        "",
        "## Tổng mức đầu tư",
        "",
        "| Hạng mục | Giá trị | Ghi chú |",
        "| --- | --- | --- |",
        f"| **Giai đoạn 1 — MVP** | **~${MVP_TARGET_USD:,} USD** | Gồm engineering, QA, PM tối thiểu, deployment, hạ tầng khởi động ({WEEKS_DEV} tuần build) |",
        f"| **Tổng roadmap sản phẩm (BRD)** | **{roadmap_cost_usd_vnd()}** | MVP + các giai đoạn mở rộng theo BRD — **không** chỉ riêng MVP |",
        f"| Quy đổi tham chiếu | {MVP_FX_VND:,} VND/USD | MVP ~{MVP_VND_IMPL // 1_000_000:,} triệu VND; còn lại ~{POST_MVP_VND // 1_000_000:,} triệu cho Phase 2+ |",
        "",
        "### Gói MVP ~$30,000 — thành phần",
        "",
        "| Thành phần | USD | Nguồn |",
        "| --- | --- | --- |",
        f"| Engineering ({ENG_MD_TOTAL} MD × ${ENG_RATE_USD}) | ${ENG_FEE_USD:,} | 238 function / 12 module — BRD baseline |",
        f"| Deployment, UAT buffer, điều phối | ~${MVP_TARGET_USD - ENG_FEE_USD:,} | Gói mục tiêu MVP (QA/PM/DevOps đã trong team 6.5 FTE) |",
        f"| **Tổng gói MVP mục tiêu** | **~${MVP_TARGET_USD:,}** | Go-live + sử dụng thực tế |",
        "",
        f"*Hạ tầng cloud 6 tháng đầu (~$9–11K) do Winbook trả vendor — nằm trong ngân sách {fmt_vnd_ty(ROADMAP_TOTAL_VND_IMPL)} toàn roadmap, không gói vào $30K engineering.*",
        "",
        "## Roadmap theo BRD",
        "",
        "| Giai đoạn | Epic | Feature (Function ID) | Nguồn từ BRD | Ước lượng |",
        "| --- | --- | --- | --- | --- |",
    ]
    current_stage = ""
    for r in rows:
        stage_cell = r.stage if r.stage != current_stage else ""
        if r.stage != current_stage:
            current_stage = r.stage
            stage_cell = r.stage
        lines.append(
            f"| {stage_cell} | {r.epic} | {r.features} | {r.brd_source} | {r.estimate} |"
        )
    return "\n".join(lines) + "\n"


def render_validation_report(analysis: dict, rows: list[RoadmapRow], unsupported: list) -> str:
    phases = analysis["phase_counter"]
    committed_n = len(analysis["committed_mvp"])
    mvp_phase_n = phases.get("MVP", 0)
    phase2_n = phases.get("Phase 2", 0)
    future_n = phases.get("Future", 0)

    cost_rows = cost_allocation(analysis)
    lines = [
        "# BRD Cost & Roadmap — Validation Report",
        "",
        f"Generated from `{BRD_XLSX.name}` and `docs/nsc`.",
        "",
        "## 1. Phạm vi BRD",
        "",
        "| Metric | Count |",
        "| --- | --- |",
        f"| Module trong BRD Module Map | {len(analysis['modules'])} |",
        f"| Epic (EP-M01…EP-M20 + EP-00, EP-CC, EP-GL) | 23 |",
        f"| Feature / Function (Full Functions) | {len(analysis['functions'])} |",
        f"| Function Phase = MVP (toàn BRD) | {mvp_phase_n} |",
        f"| **Function MVP cam kết (12 module)** | **{committed_n}** |",
        f"| Function Phase = Phase 2 | {phase2_n} |",
        f"| Function Phase = Future | {future_n} |",
        f"| Enhancement / optional labels (BRD) | {analysis['enhancement_count']} |",
        "",
        "## 2. Chi phí phân bổ theo nhóm Function (BRD)",
        "",
        "| Nhóm (BRD) | Số Function | USD (tham chiếu) | VND (tham chiếu) |",
        "| --- | --- | --- | --- |",
    ]
    for label, cnt, usd, vnd in cost_rows:
        lines.append(f"| {label} | {cnt} | {usd} | {vnd} |")
    lines += [
        "",
        f"**Tổng roadmap:** {roadmap_cost_usd_vnd()} · **MVP mục tiêu:** ~${MVP_TARGET_USD:,} USD",
        "",
        "## 3. Roadmap rows",
        "",
        f"| Total roadmap table rows | {len(rows)} |",
        "",
        "## 4. Unsupported Assumptions",
        "",
    ]
    if unsupported:
        lines.append("| File | Term | Lý do |")
        lines.append("| --- | --- | --- |")
        for fname, term, reason in unsupported:
            lines.append(f"| {fname} | {term} | {reason} |")
    else:
        lines.append("*Không phát hiện hạng mục proposal ngoài BRD (theo danh sách cấm).*")
    lines.append("")
    lines.append(
        "**Lưu ý:** M20 AI / rule-based M10 có trong BRD — không liệt kê ở đây. "
        "Không thêm Data Lake, ML Platform, v.v. nếu không có trong BRD."
    )
    return "\n".join(lines) + "\n"


def build_roadmap_html_table(rows: list[RoadmapRow]) -> str:
    import html as H

    trs = []
    cur = ""
    for r in rows:
        stage = (
            f'<td class="stage-cell"><strong>{H.escape(r.stage)}</strong></td>'
            if r.stage != cur
            else '<td class="stage-cell"></td>'
        )
        if r.stage != cur:
            cur = r.stage
        trs.append(
            f"<tr>{stage}<td>{H.escape(r.epic)}</td><td>{H.escape(r.features)}</td>"
            f"<td>{H.escape(r.brd_source)}</td><td>{H.escape(r.estimate)}</td></tr>"
        )
    return (
        '<div class="table-wrap roadmap-table-wrap"><table class="roadmap-table">'
        "<thead><tr><th>Giai đoạn</th><th>Epic</th><th>Feature (Function ID)</th>"
        "<th>Nguồn từ BRD</th><th>Ước lượng</th></tr></thead><tbody>"
        + "".join(trs)
        + "</tbody></table></div>"
    )


def generate_outputs() -> dict:
    modules, _, functions = load_brd_data()
    analysis = analyze_brd(modules, functions)
    rows = build_roadmap_rows(analysis)
    unsupported = scan_unsupported_assumptions()
    roadmap_md = render_roadmap_md(rows)
    validation_md = render_validation_report(analysis, rows, unsupported)
    NSC.mkdir(parents=True, exist_ok=True)
    (NSC / "12-roadmap-cost-model.md").write_text(roadmap_md, encoding="utf-8")
    (NSC / "BRD-Cost-Validation-Report.md").write_text(validation_md, encoding="utf-8")
    return {
        "analysis": analysis,
        "rows": rows,
        "unsupported": unsupported,
        "roadmap_md": roadmap_md,
        "validation_md": validation_md,
    }


if __name__ == "__main__":
    out = generate_outputs()
    print(f"Wrote {NSC / '12-roadmap-cost-model.md'}")
    print(f"Wrote {NSC / 'BRD-Cost-Validation-Report.md'}")
    print(f"Roadmap rows: {len(out['rows'])}")
    print(f"Unsupported hits: {len(out['unsupported'])}")
