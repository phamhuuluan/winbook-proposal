"""Information Architecture UI for NSC Winbook explainer (multi-view SPA)."""
from __future__ import annotations

import json
import re
from typing import Callable

from nsc_table_utils import (
    ENG_FEE_USD,
    ENG_MD_TOTAL,
    MVP_FN_COMMITTED,
    MVP_TARGET_USD,
    WEEKS_DEV,
    WEEKS_DISCOVERY,
)

N_EPICS = 23
N_FEATURES_TOTAL = 380

# (group_id, label, icon, module mids, short_desc)
BUSINESS_GROUPS = [
    ("account", "Account", "🔐", ["M01 ACC"], "Đăng ký, đăng nhập, phân quyền, thiết bị"),
    (
        "learning",
        "Learning",
        "📚",
        ["M02 KNW", "M05 CRS", "M08 QB", "M09 EXM", "M10 LRN"],
        "Cây kiến thức, khóa học, ngân hàng đề, thi & gợi ý ôn",
    ),
    ("video", "Video", "🎬", ["M07 VID"], "Phát bài, kiểm soát truy cập, tiến độ xem"),
    ("payment", "Payment", "💳", ["M11 COM", "M06 ACT"], "Mua hàng, thanh toán, mã cào"),
    ("admin", "Admin & Reporting", "📊", ["M04 ADM"], "Dashboard CEO, báo cáo, cấu hình"),
    ("content", "Content", "📝", ["M03 CMS"], "Soạn duyệt xuất bản nội dung"),
    ("support", "Support", "🎧", ["M15 SUP"], "CSKH, kênh liên hệ"),
]

TECH_VIEWS = [
    ("tech-overview", "stack", "Stack & Overview"),
    ("tech-diagrams", "flow", "System Flows"),
    ("tech-epics", "epic", "Epics"),
    ("tech-timeline", "timeline", "Sprint Timeline"),
    ("tech-phase0", "phase", "Phase 0 — Discovery"),
    ("tech-phase1", "phase", "Phase 1 — Build"),
    ("tech-team", "team", "Team Structure"),
    ("tech-features", "feature", "Function Catalog"),
    ("tech-roadmap-doc", "roadmap", "Roadmap Model"),
    ("tech-cost-appendix", "cost", "Cost Appendix"),
    ("tech-assumptions", "assumption", "Assumptions"),
    ("tech-risks", "risk", "Risks & Mitigation"),
    ("tech-casestudy", "case", "Case Study"),
]

# Technical sidebar: subsection label → view ids (2-level max under TECHNICAL)
TECH_NAV_GROUPS: list[tuple[str, list[str]]] = [
    ("Architecture", ["tech-overview", "tech-diagrams"]),
    ("Delivery & Planning", ["tech-epics", "tech-timeline", "tech-phase0", "tech-phase1", "tech-team"]),
    ("BRD Detail", ["tech-features", "tech-roadmap-doc", "tech-cost-appendix"]),
    ("Risk & Quality", ["tech-assumptions", "tech-risks", "tech-casestudy"]),
]

_TECH_LABEL = {vid: label for vid, _icon, label in TECH_VIEWS}

# Outline SVG icons (16×16, stroke 1.5) — one style, no emoji
_SVG = {
    "overview": '<svg viewBox="0 0 16 16" aria-hidden="true"><rect x="2" y="2" width="5" height="5" rx="1" fill="none" stroke="currentColor" stroke-width="1.5"/><rect x="9" y="2" width="5" height="5" rx="1" fill="none" stroke="currentColor" stroke-width="1.5"/><rect x="2" y="9" width="5" height="5" rx="1" fill="none" stroke="currentColor" stroke-width="1.5"/><rect x="9" y="9" width="5" height="5" rx="1" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>',
    "scope": '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="5.5" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="8" cy="8" r="2" fill="currentColor"/></svg>',
    "timeline": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 4h12M2 8h8M2 12h10" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    "cost": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 12V6l5-3 5 3v6" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M8 9v3" stroke="currentColor" stroke-width="1.5"/></svg>',
    "roadmap": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 12l4-4 3 3 5-6" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "modules": '<svg viewBox="0 0 16 16" aria-hidden="true"><rect x="2" y="2" width="12" height="4" rx="1" fill="none" stroke="currentColor" stroke-width="1.5"/><rect x="2" y="8" width="12" height="6" rx="1" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>',
    "module": '<svg viewBox="0 0 16 16" aria-hidden="true"><rect x="3" y="3" width="10" height="10" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>',
    "feature": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 8l3 3 5-6" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "video": '<svg viewBox="0 0 16 16" aria-hidden="true"><rect x="2" y="4" width="9" height="8" rx="1" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M11 6.5l3-1.5v6l-3-1.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>',
    "infra": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 13h10M5 13V7l3-2 3 2v6" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M8 5V3" stroke="currentColor" stroke-width="1.5"/></svg>',
    "technical": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6 2l-4 7h4l-1 5 8-11h-4l1-1z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>',
    "stack": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 2l5 3-5 3-5-3 5-3zM3 8l5 3 5-3M3 11l5 3 5-3" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>',
    "flow": '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="4" cy="4" r="2" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="12" cy="8" r="2" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="4" cy="12" r="2" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M6 4h4l2 2M6 12h4l-2-2" stroke="currentColor" stroke-width="1.5"/></svg>',
    "epic": '<svg viewBox="0 0 16 16" aria-hidden="true"><rect x="2" y="3" width="12" height="10" rx="1" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M5 6h6M5 9h4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    "phase": '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="5.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 4.5V8l2.5 1.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    "team": '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="6" cy="5" r="2" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="11" cy="6" r="1.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M2 13c0-2.2 1.8-4 4-4s4 1.8 4 4M9 13c0-1.5 1-2.8 2.5-3.2" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>',
    "assumption": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 2v2M8 12v2M2 8h2M12 8h2" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/><circle cx="8" cy="8" r="3" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>',
    "risk": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 2l6 10H2L8 2z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M8 6v3M8 11h.01" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    "case": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 3h10v10H3z" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M5 6h6M5 9h4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    "faq": '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="5.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M6.2 6a1.8 1.8 0 013.1 1.2c0 1.2-1.3 1.5-1.3 2.8M8 11.5h.01" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    "glossary": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2h8v12H4z" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M6 5h4M6 8h4M6 11h2" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    "chevron": '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
}


def _icon(name: str) -> str:
    return f'<span class="nav-icon">{_SVG.get(name, _SVG["module"])}</span>'


def _nav_link(view_id: str, label: str, icon: str, *, active: bool = False) -> str:
    cls = "nav-item" + (" active" if active else "")
    return (
        f'<a href="#view/{view_id}" class="{cls}" data-nav="{view_id}">'
        f'{_icon(icon)}<span class="nav-label">{label}</span></a>'
    )


def build_sidebar_header(
    *,
    total_weeks: int,
    weeks_dev: int,
    weeks_discovery: int,
    mvp_fn: int,
    esc: Callable,
) -> str:
    progress_pct = min(100, int((weeks_discovery + weeks_dev) / max(total_weeks, 1) * 100))
    return f"""
<div class="sidebar-brand">
  <div class="brand-row">
    <span class="brand-mark" aria-hidden="true">W</span>
    <div class="brand-text">
      <span class="brand-title">Winbook MVP</span>
      <span class="brand-meta">Implementation Proposal · BRD Ver4</span>
    </div>
  </div>
  <div class="brand-kpis">
    <span class="brand-kpi"><strong>{esc(str(mvp_fn))}</strong> fn</span>
    <span class="brand-kpi-sep">·</span>
    <span class="brand-kpi"><strong>{weeks_dev}W</strong> build</span>
    <span class="brand-kpi-sep">·</span>
    <span class="brand-kpi"><strong>{total_weeks}W</strong> total</span>
  </div>
  <div class="status-progress" role="progressbar" aria-valuenow="{progress_pct}" aria-valuemin="0" aria-valuemax="100" aria-label="Timeline">
    <span class="status-progress-fill" style="width:{progress_pct}%"></span>
  </div>
</div>
<div class="nav-search">
  <input type="search" id="navSearch" placeholder="Tìm trong menu…" autocomplete="off" aria-label="Tìm navigation">
</div>
"""


def build_ia_sidebar(module_titles: dict[str, str], esc: Callable) -> str:
    tech_by_id = {vid: (icon, label) for vid, icon, label in TECH_VIEWS}
    module_links = ""
    for mid, title in module_titles.items():
        code = esc(mid.split()[0] if " " in mid else mid)
        short = esc(title)
        module_links += _nav_link(f"module-{mod_slug(mid)}", f"{code} · {short}", "module")

    tech_body = ""
    for group_name, view_ids in TECH_NAV_GROUPS:
        tech_body += f'<p class="nav-subsection">{esc(group_name)}</p>'
        for vid in view_ids:
            icon, label = tech_by_id.get(vid, ("module", vid))
            tech_body += _nav_link(vid, esc(label), icon)

    return f"""
<nav class="side-nav" aria-label="Proposal navigation">
  <div class="nav-section">
    <p class="nav-section-title">Project</p>
    {_nav_link("overview", "Overview", "overview", active=True)}
  </div>

  <div class="nav-section">
    <p class="nav-section-title">Planning</p>
    <details class="nav-expand" id="navMvp">
      <summary class="nav-item nav-parent">
        {_icon("scope")}<span class="nav-label">MVP</span>
        <span class="nav-chevron">{_SVG["chevron"]}</span>
      </summary>
      <div class="nav-children">
        {_nav_link("mvp-scope", "Scope", "scope")}
        {_nav_link("mvp-timeline", "Timeline", "timeline")}
        {_nav_link("mvp-cost", "Cost", "cost")}
      </div>
    </details>
    {_nav_link("roadmap", "Product Roadmap", "roadmap")}
  </div>

  <div class="nav-section">
    <p class="nav-section-title">Product</p>
    {_nav_link("modules", "Module Map", "modules")}
    <details class="nav-expand" id="navModules">
      <summary class="nav-item nav-parent">
        {_icon("module")}<span class="nav-label">Modules (BRD)</span>
        <span class="nav-chevron">{_SVG["chevron"]}</span>
      </summary>
      <div class="nav-children nav-children-compact">
        {module_links}
      </div>
    </details>
    {_nav_link("features", "Features", "feature")}
    {_nav_link("video", "Video Delivery", "video")}
    {_nav_link("infrastructure", "Infrastructure", "infra")}
  </div>

  <div class="nav-section nav-section-tech">
    <p class="nav-section-title">Technical</p>
    <details class="nav-expand nav-expand-tech" id="navTechnical">
      <summary class="nav-item nav-parent">
        {_icon("technical")}<span class="nav-label">Technical Detail</span>
        <span class="nav-chevron">{_SVG["chevron"]}</span>
      </summary>
      <div class="nav-children nav-children-tech">
        {tech_body}
      </div>
    </details>
  </div>

  <div class="nav-section">
    <p class="nav-section-title">Reference</p>
    {_nav_link("faq", "FAQ", "faq")}
    {_nav_link("glossary", "Glossary", "glossary")}
  </div>
</nav>
"""


def mod_slug(mid: str) -> str:
    s = re.sub(r"[^\w\s-]", "", mid, flags=re.UNICODE).strip().lower()
    return re.sub(r"[-\s]+", "-", s)[:40] or "module"


def parse_features_data(parse_md: Callable, nsc_dir) -> list[dict]:
    path = nsc_dir / "04-features.md"
    if not path.exists():
        return []
    out: list[dict] = []
    for b in parse_md(path):
        if b.get("type") != "table":
            continue
        rows = b.get("rows") or []
        if not rows or rows[0][0] != "Epic":
            continue
        for row in rows[1:]:
            if len(row) < 5:
                continue
            phase = row[10].strip() if len(row) > 10 else ""
            out.append(
                {
                    "epic": row[0].strip(),
                    "id": row[1].strip(),
                    "module": row[2].strip() if len(row) > 2 else "",
                    "type": row[3].strip() if len(row) > 3 else "",
                    "name": row[4].strip() if len(row) > 4 else "",
                    "desc": (row[5][:280] + "…") if len(row) > 5 and len(row[5]) > 280 else (row[5] if len(row) > 5 else ""),
                    "phase": phase,
                }
            )
    return out


def wrap_view(
    view_id: str,
    title: str,
    breadcrumb: str,
    body: str,
    *,
    tech: bool = False,
    default: bool = False,
    subtitle: str = "",
) -> str:
    tech_cls = " tech-view" if tech else ""
    active = " is-active" if default else ""
    hidden = "" if default else " hidden"
    sub = f'<p class="view-subtitle">{subtitle}</p>' if subtitle else ""
    tech_badge = '<span class="tech-badge">Technical</span>' if tech else ""
    return f"""
<section class="view-panel{tech_cls}{active}" data-view="{view_id}" id="view-{view_id}"{hidden}>
  <header class="view-header">
    <p class="breadcrumb">{breadcrumb}</p>
    <div class="view-title-row">{tech_badge}<h1>{title}</h1></div>
    {sub}
  </header>
  <div class="view-body">{body}</div>
</section>
"""


def build_modules_grid(module_titles: dict[str, str], esc: Callable) -> str:
    cards = []
    for gid, label, _icon, mids, desc in BUSINESS_GROUPS:
        mod_links = "".join(
            f'<a class="mod-link" href="#view/module-{mod_slug(m)}" data-nav="module-{mod_slug(m)}">'
            f'{esc(m.split()[0] if " " in m else m)} · {esc(module_titles.get(m, m))}</a>'
            for m in mids
        )
        cards.append(
            f'<article class="module-group-card">'
            f'<h3>{esc(label)}</h3>'
            f'<p class="mgc-desc">{esc(desc)}</p>'
            f'<div class="mod-links">{mod_links}</div></article>'
        )
    return f'<div class="module-group-grid">{"".join(cards)}</div>'


def build_business_group_view(
    gid: str,
    label: str,
    icon: str,
    mids: list[str],
    desc: str,
    module_cards_html: dict[str, str],
    module_titles: dict[str, str],
    esc: Callable,
) -> str:
    parts = []
    for m in mids:
        card = module_cards_html.get(m, "")
        if not card:
            continue
        title = module_titles.get(m, m)
        parts.append(
            f'<details class="module-accordion"><summary>{esc(m)} — {esc(title)}</summary>'
            f'<div class="acc-body">{card}</div></details>'
        )
    body = f"""
<p class="lead">{esc(desc)}</p>
<div class="module-detail-list">{"".join(parts)}</div>
<p class="view-hint"><a href="#view/modules" data-nav="modules">← Tất cả module</a></p>
"""
    return wrap_view(
        f"business-{gid}",
        f"{icon} {label}",
        f'<a href="#view/overview" data-nav="overview">Overview</a> › <a href="#view/modules" data-nav="modules">Modules</a> › {esc(label)}',
        body,
    )


def build_bottom_nav() -> str:
    items = [
        ("overview", _SVG["overview"], "Overview"),
        ("modules", _SVG["modules"], "Modules"),
        ("features", _SVG["feature"], "Features"),
        ("mvp-cost", _SVG["cost"], "Cost"),
        ("infrastructure", _SVG["infra"], "Infra"),
    ]
    links = ""
    for vid, icon, label in items:
        active = ' class="active"' if vid == "overview" else ""
        links += (
            f'<a href="#view/{vid}" data-nav="{vid}"{active}>'
            f'<span class="bn-icon">{icon}</span>{label}</a>'
        )
    return f'<nav class="bottom-nav" aria-label="Mobile navigation">{links}</nav>'


def build_feature_browser(features: list[dict], esc: Callable) -> str:
    data = json.dumps(features, ensure_ascii=False)
    epic_opts = sorted({f["epic"] for f in features})
    mod_opts = sorted({f["module"] for f in features if f.get("module")})
    epic_select = '<option value="">Tất cả Epic</option>' + "".join(
        f'<option value="{esc(e)}">{esc(e)}</option>' for e in epic_opts
    )
    mod_select = '<option value="">Tất cả Module</option>' + "".join(
        f'<option value="{esc(m)}">{esc(m)}</option>' for m in mod_opts
    )
    body = f"""
<div class="feature-toolbar">
  <input type="search" id="featureSearch" placeholder="Tìm Feature ID hoặc tên…" autocomplete="off">
  <select id="featureFilterEpic">{epic_select}</select>
  <select id="featureFilterModule">{mod_select}</select>
  <select id="featureFilterPhase">
    <option value="">Mọi phase</option>
    <option value="MVP">MVP</option>
    <option value="Phase 2">Phase 2+</option>
  </select>
  <span id="featureCount" class="feature-count"></span>
</div>
<div id="featureList" class="feature-list" aria-live="polite"></div>
<script type="application/json" id="featureData">{data}</script>
"""
    return wrap_view(
        "features",
        "Features",
        '<a href="#view/overview" data-nav="overview">Overview</a> › Features',
        body,
    )


def build_executive_body(
    *,
    flow_system: str,
    timeline_html: str,
    cost_snippet: str,
    tech_chips: str,
    total_weeks: int,
    esc: Callable,
) -> str:
    return f"""
<div class="hero-summary">
  <p class="hero-lead">Nền tảng web học tập THPT — <strong>12 module</strong>, <strong>{MVP_FN_COMMITTED} function</strong> MVP, giao trong <strong>{total_weeks} tuần</strong>.</p>
  <div class="kpi-grid">
    <div class="kpi-card primary"><span class="kpi-n">12</span><span class="kpi-l">Module</span></div>
    <div class="kpi-card"><span class="kpi-n">{MVP_FN_COMMITTED}</span><span class="kpi-l">Function MVP</span></div>
    <div class="kpi-card"><span class="kpi-n">{total_weeks}W</span><span class="kpi-l">Timeline</span></div>
    <div class="kpi-card accent"><span class="kpi-n">${MVP_TARGET_USD // 1000}K</span><span class="kpi-l">USD MVP</span></div>
    <div class="kpi-card"><span class="kpi-n">{N_EPICS}</span><span class="kpi-l">Epic</span></div>
    <div class="kpi-card"><span class="kpi-n">6.5</span><span class="kpi-l">FTE</span></div>
  </div>
</div>
<div class="quick-nav-grid">
  <a class="qn-card" href="#view/mvp-scope" data-nav="mvp-scope"><span class="qn-label">Scope</span><small>12 module · {MVP_FN_COMMITTED} fn</small></a>
  <a class="qn-card" href="#view/mvp-timeline" data-nav="mvp-timeline"><span class="qn-label">Timeline</span><small>{WEEKS_DISCOVERY}W + {WEEKS_DEV}W + UAT</small></a>
  <a class="qn-card" href="#view/mvp-cost" data-nav="mvp-cost"><span class="qn-label">Cost</span><small>~${MVP_TARGET_USD:,} MVP</small></a>
  <a class="qn-card" href="#view/modules" data-nav="modules"><span class="qn-label">Modules</span><small>M01–M11, M15</small></a>
  <a class="qn-card" href="#view/features" data-nav="features"><span class="qn-label">Features</span><small>{N_FEATURES_TOTAL} function BRD</small></a>
  <a class="qn-card" href="#view/roadmap" data-nav="roadmap"><span class="qn-label">Roadmap</span><small>Phase 2+ backlog</small></a>
</div>
<div class="dash-row">
  <div class="dash-card">
    <h3>Timeline</h3>
    {timeline_html}
    <a class="dash-link" href="#view/mvp-timeline" data-nav="mvp-timeline">Chi tiết →</a>
  </div>
  <div class="dash-card">
    <h3>Đầu tư MVP</h3>
    {cost_snippet}
    <a class="dash-link" href="#view/mvp-cost" data-nav="mvp-cost">Bảng giá →</a>
  </div>
</div>
<div class="dash-card">
  <h3>Luồng nghiệp vụ</h3>
  {flow_system}
</div>
<div class="dash-card">
  <h3>Stack</h3>
  <div class="tech-chips">{tech_chips}</div>
</div>
"""


IA_LAYOUT_CSS = """
/* ── Layout & views ── */
.view-panel { display: none; animation: viewIn .22s ease; }
.view-panel.is-active { display: block; }
.view-panel[hidden] { display: none !important; }
@keyframes viewIn { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: none; } }
.main-shell { flex: 1; margin-left: var(--sidebar-w); min-width: 0; }
.main { max-width: 920px; margin: 0 auto; padding: var(--space-8) var(--space-8) 5rem; }
.view-header { margin-bottom: var(--space-6); padding-bottom: var(--space-4); border-bottom: 1px solid var(--border-subtle); }
.view-header h1 { font-size: 1.75rem; font-weight: 650; letter-spacing: -.025em; margin: 0; line-height: 1.25; }
.view-title-row { display: flex; align-items: center; gap: .65rem; flex-wrap: wrap; }
.view-subtitle { margin: .5rem 0 0; font-size: .9375rem; color: var(--text-secondary); line-height: 1.55; max-width: 52ch; }
.view-hint { font-size: .8125rem; color: var(--muted); margin-top: var(--space-4); }
.tech-badge {
  font-size: .625rem; font-weight: 650; letter-spacing: .06em; text-transform: uppercase;
  padding: .2rem .45rem; border-radius: 4px; background: var(--bg-subtle);
  border: 1px solid var(--border); color: var(--muted);
}

/* ── Top bar ── */
.top-bar {
  display: flex; align-items: center; justify-content: space-between; gap: var(--space-4);
  padding: .65rem var(--space-8); border-bottom: 1px solid var(--border);
  background: color-mix(in srgb, var(--surface) 85%, transparent);
  backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
  position: sticky; top: 0; z-index: 50;
}
.top-bar-title { font-weight: 600; font-size: .875rem; margin: 0; color: var(--text); letter-spacing: -.01em; }
.top-bar-actions { display: flex; gap: .4rem; flex-wrap: wrap; align-items: center; }

/* ── Sidebar brand ── */
.sidebar { padding: 0; width: var(--sidebar-w); display: flex; flex-direction: column; }
.sidebar #sidebarNav { flex: 1; overflow-y: auto; padding: 0; }
.sidebar-brand {
  padding: var(--space-4) var(--space-4) var(--space-3);
  border-bottom: 1px solid var(--border); flex-shrink: 0;
}
.brand-row { display: flex; align-items: center; gap: .65rem; margin-bottom: .65rem; }
.brand-mark {
  width: 2.125rem; height: 2.125rem; border-radius: 9px;
  background: var(--text); color: var(--surface);
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: .9375rem; flex-shrink: 0;
}
.brand-text { display: flex; flex-direction: column; gap: .12rem; min-width: 0; }
.brand-title { font-size: .9375rem; font-weight: 650; line-height: 1.2; letter-spacing: -.02em; }
.brand-meta { font-size: .6875rem; color: var(--muted); letter-spacing: .01em; }
.brand-kpis { display: flex; align-items: center; gap: .35rem; flex-wrap: wrap; font-size: .75rem; color: var(--muted); margin-bottom: .55rem; }
.brand-kpi strong { color: var(--text); font-weight: 600; }
.brand-kpi-sep { opacity: .4; }
.status-progress { height: 3px; border-radius: 99px; background: var(--border); overflow: hidden; }
.status-progress-fill { display: block; height: 100%; background: var(--accent); border-radius: 99px; transition: width .3s ease; }

/* ── Nav search ── */
.nav-search { padding: .55rem var(--space-3) .35rem; border-bottom: 1px solid var(--border-subtle); flex-shrink: 0; }
.nav-search input {
  width: 100%; padding: .45rem .65rem; border: 1px solid var(--border);
  border-radius: 6px; background: var(--bg-subtle); color: var(--text);
  font-size: .8125rem; outline: none; transition: border-color .15s, box-shadow .15s;
}
.nav-search input:focus { border-color: var(--accent); box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 18%, transparent); }
.nav-search input::placeholder { color: var(--muted); }

/* ── Side navigation ── */
.side-nav { padding: .4rem 0 1.25rem; }
.nav-section { padding: .25rem .55rem .1rem; }
.nav-section + .nav-section { margin-top: .15rem; }
.nav-section-title {
  margin: 0; padding: .5rem .55rem .25rem; font-size: .625rem; font-weight: 650;
  letter-spacing: .1em; text-transform: uppercase; color: var(--muted);
}
.nav-item {
  position: relative; display: flex; align-items: center; gap: .5rem;
  padding: .38rem .55rem; margin: 1px 0; border-radius: 6px;
  font-size: .8125rem; color: var(--text-secondary); text-decoration: none;
  line-height: 1.35; border: none; transition: background .12s, color .12s;
}
a.nav-item { cursor: pointer; }
.nav-item:hover { background: var(--bg-subtle); color: var(--text); text-decoration: none; }
.nav-item.active {
  background: var(--accent-soft); color: var(--accent-text); font-weight: 550;
}
.nav-item.active::before {
  content: ''; position: absolute; left: 0; top: 50%; transform: translateY(-50%);
  width: 3px; height: 1.1rem; border-radius: 0 2px 2px 0; background: var(--accent);
}
.nav-item.active .nav-icon { color: var(--accent); }
.nav-icon {
  width: 1rem; height: 1rem; flex-shrink: 0; display: flex;
  align-items: center; justify-content: center; color: var(--muted);
}
.nav-icon svg { width: 15px; height: 15px; display: block; }
.nav-label { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.nav-chevron { width: .75rem; height: .75rem; flex-shrink: 0; color: var(--muted); transition: transform .15s ease; display: flex; }
.nav-chevron svg { width: 11px; height: 11px; }
.nav-expand > summary { list-style: none; cursor: pointer; }
.nav-expand > summary::-webkit-details-marker { display: none; }
.nav-parent { user-select: none; }
.nav-expand[open] > summary .nav-chevron { transform: rotate(90deg); }
.nav-expand[open] > summary.nav-parent { color: var(--text); font-weight: 550; }
.nav-children { padding: .05rem 0 .2rem .15rem; margin: 0 0 0 .65rem; border-left: 1px solid var(--border-subtle); }
.nav-children-compact .nav-item { font-size: .78125rem; padding: .32rem .5rem; }
.nav-children-compact .nav-icon svg { width: 13px; height: 13px; }
.nav-children-tech { padding-bottom: .3rem; }
.nav-subsection {
  margin: .5rem 0 .1rem; padding: 0 .55rem; font-size: .625rem; font-weight: 600;
  letter-spacing: .06em; text-transform: uppercase; color: var(--muted);
}
.nav-section-tech { margin-top: .2rem; padding-top: .35rem; border-top: 1px solid var(--border-subtle); }

/* ── Hero & KPIs ── */
.hero-summary { margin-bottom: var(--space-6); }
.hero-lead { font-size: 1.0625rem; color: var(--text-secondary); line-height: 1.6; margin: 0 0 var(--space-4); max-width: 56ch; }
.kpi-grid {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(108px, 1fr));
  gap: .65rem;
}
.kpi-card {
  padding: .85rem .75rem; border-radius: var(--radius); border: 1px solid var(--border);
  background: var(--surface); text-align: center;
}
.kpi-card.primary { border-color: color-mix(in srgb, var(--accent) 35%, var(--border)); background: var(--accent-soft); }
.kpi-card.accent .kpi-n { color: var(--accent); }
.kpi-n { display: block; font-size: 1.375rem; font-weight: 700; line-height: 1.2; letter-spacing: -.02em; }
.kpi-l { display: block; font-size: .6875rem; color: var(--muted); margin-top: .2rem; font-weight: 500; }

/* ── Quick nav & dash cards ── */
.quick-nav-grid {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(130px, 1fr));
  gap: .65rem; margin-bottom: var(--space-6);
}
.qn-card {
  display: flex; flex-direction: column; gap: .15rem; padding: .85rem .95rem;
  border: 1px solid var(--border); border-radius: var(--radius); background: var(--surface);
  text-decoration: none; color: var(--text); transition: border-color .15s, box-shadow .15s;
}
.qn-card:hover { border-color: color-mix(in srgb, var(--accent) 40%, var(--border)); box-shadow: var(--shadow-sm); text-decoration: none; }
.qn-label { font-size: .875rem; font-weight: 600; letter-spacing: -.01em; }
.qn-card small { color: var(--muted); font-size: .75rem; line-height: 1.35; }
.dash-row { display: grid; grid-template-columns: 1fr 1fr; gap: .85rem; margin-bottom: .85rem; }
@media (max-width: 720px) { .dash-row { grid-template-columns: 1fr; } }
.dash-card {
  padding: var(--space-4) var(--space-5); border-radius: var(--radius-lg);
  border: 1px solid var(--border); background: var(--surface); margin-bottom: .85rem;
}
.dash-card h3 { margin: 0 0 .75rem; font-size: .8125rem; font-weight: 650; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); }
.dash-link { font-size: .8125rem; color: var(--accent); font-weight: 550; text-decoration: none; display: inline-block; margin-top: .65rem; }
.dash-link:hover { text-decoration: underline; }
.tech-chips { display: flex; flex-wrap: wrap; gap: .35rem; }
.tech-chips span {
  padding: .22rem .55rem; border-radius: 999px; font-size: .75rem; font-weight: 500;
  background: var(--bg-subtle); border: 1px solid var(--border); color: var(--text-secondary);
}

/* ── Module map ── */
.module-group-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: .85rem; }
.module-group-card {
  padding: var(--space-4) var(--space-5); border: 1px solid var(--border);
  border-radius: var(--radius-lg); background: var(--surface);
}
.module-group-card h3 { margin: 0 0 .35rem; font-size: .9375rem; font-weight: 650; letter-spacing: -.01em; }
.mgc-desc { margin: 0 0 .75rem; font-size: .8125rem; color: var(--muted); line-height: 1.45; }
.mod-links { display: flex; flex-direction: column; gap: .2rem; }
.mod-link {
  font-size: .8125rem; color: var(--accent); text-decoration: none; padding: .25rem 0;
  border-bottom: 1px solid var(--border-subtle);
}
.mod-link:last-child { border-bottom: none; }
.mod-link:hover { text-decoration: underline; }

/* ── Module detail ── */
.module-detail-list { display: flex; flex-direction: column; gap: .65rem; }
.module-accordion { border: 1px solid var(--border); border-radius: var(--radius); background: var(--surface); overflow: hidden; }
.module-accordion summary {
  padding: .75rem 1rem; cursor: pointer; font-weight: 600; font-size: .875rem;
  list-style: none; background: var(--bg-subtle);
}
.module-accordion summary::-webkit-details-marker { display: none; }
.module-accordion .acc-body { padding: var(--space-4); border-top: 1px solid var(--border-subtle); }

/* ── Feature list ── */
.feature-toolbar {
  display: flex; flex-wrap: wrap; gap: .45rem; align-items: center; margin-bottom: var(--space-4);
  padding: var(--space-3) var(--space-4); background: var(--surface);
  border: 1px solid var(--border); border-radius: var(--radius-lg);
}
.feature-toolbar input[type=search] {
  flex: 1; min-width: 160px; padding: .45rem .65rem; border: 1px solid var(--border);
  border-radius: 6px; background: var(--bg-subtle); color: var(--text); font-size: .8125rem;
}
.feature-toolbar select {
  padding: .4rem .55rem; border: 1px solid var(--border); border-radius: 6px;
  background: var(--bg-subtle); color: var(--text); font-size: .8125rem;
}
.feature-count { font-size: .8125rem; color: var(--muted); margin-left: auto; font-weight: 500; }
.feature-list .epic-group {
  border: 1px solid var(--border); border-radius: var(--radius); margin-bottom: .45rem;
  background: var(--surface); overflow: hidden;
}
.feature-list .epic-group summary {
  display: flex; justify-content: space-between; align-items: center;
  padding: .55rem .85rem; font-weight: 600; font-size: .8125rem; cursor: pointer;
  background: var(--bg-subtle); list-style: none;
}
.feature-list .epic-group summary::-webkit-details-marker { display: none; }
.epic-count { font-size: .75rem; font-weight: 500; color: var(--muted); background: var(--surface); padding: .1rem .4rem; border-radius: 999px; border: 1px solid var(--border); }
.feat-rows { border-top: 1px solid var(--border-subtle); }
.feat-row {
  display: grid; grid-template-columns: 5.5rem 1fr auto; gap: .65rem; align-items: baseline;
  padding: .45rem .85rem; font-size: .8125rem; border-bottom: 1px solid var(--border-subtle);
}
.feat-row:last-child { border-bottom: none; }
.feat-row:hover { background: var(--bg-subtle); }
.feat-id { color: var(--accent); font-weight: 600; font-variant-numeric: tabular-nums; }
.feat-name { color: var(--text); }
.feat-meta { color: var(--muted); font-size: .75rem; white-space: nowrap; }
@media (max-width: 600px) {
  .feat-row { grid-template-columns: 4.5rem 1fr; }
  .feat-meta { grid-column: 2; white-space: normal; }
}

/* ── Tech views ── */
.tech-view .view-body { padding-left: .15rem; }
.tech-banner {
  padding: .65rem .85rem; margin-bottom: var(--space-4); border-radius: var(--radius);
  background: var(--bg-subtle); border: 1px solid var(--border); font-size: .8125rem; color: var(--muted);
}
.file-content details.tech-table-wrap { margin: var(--space-4) 0; border: 1px solid var(--border); border-radius: var(--radius); overflow: hidden; }
.file-content details.tech-table-wrap summary { font-weight: 600; font-size: .8125rem; cursor: pointer; padding: .65rem .85rem; background: var(--bg-subtle); }

/* ── Bottom nav (mobile) ── */
.bottom-nav {
  display: none; position: fixed; bottom: 0; left: 0; right: 0; z-index: 150;
  background: color-mix(in srgb, var(--surface) 92%, transparent);
  backdrop-filter: blur(12px); border-top: 1px solid var(--border);
  padding: .3rem .15rem calc(.3rem + env(safe-area-inset-bottom));
}
.bottom-nav a {
  flex: 1; display: flex; flex-direction: column; align-items: center; gap: .1rem;
  padding: .35rem .2rem; font-size: .625rem; font-weight: 500; color: var(--muted); text-decoration: none;
}
.bottom-nav a.active { color: var(--accent); }
.bottom-nav a svg { width: 18px; height: 18px; }

.btn-ghost { background: transparent; border: 1px solid var(--border); color: var(--text-secondary); }
.btn-ghost:hover { background: var(--bg-subtle); }

@media (max-width: 900px) {
  .main-shell { margin-left: 0; }
  .top-bar { padding: .6rem var(--space-4); }
  .main { padding: var(--space-4) var(--space-4) 5.5rem; }
  .bottom-nav { display: flex; }
  .menu-toggle { bottom: 4.25rem; }
  .sidebar { transform: translateX(-100%); box-shadow: none; }
  .sidebar.open { transform: translateX(0); box-shadow: var(--shadow-lg); }
}
.site-footer { margin-top: var(--space-8); padding-top: var(--space-4); border-top: 1px solid var(--border-subtle); }
.site-footer p { margin: 0; font-size: .75rem; color: var(--muted); }
.bn-icon { display: flex; align-items: center; justify-content: center; }
.bn-icon svg { width: 18px; height: 18px; }
"""


IA_JS = r"""
(function() {
  const root = document.documentElement;
  const DEFAULT_VIEW = 'overview';
  const panels = () => document.querySelectorAll('.view-panel');
  const navLinks = () => document.querySelectorAll('[data-nav]');

  function setActiveNav(id) {
    document.querySelectorAll('.side-nav .nav-item[data-nav]').forEach(a => {
      a.classList.toggle('active', a.getAttribute('data-nav') === id);
    });
    document.querySelectorAll('.bottom-nav a').forEach(a => {
      a.classList.toggle('active', a.getAttribute('data-nav') === id);
    });
    if (id.startsWith('mvp-')) document.getElementById('navMvp')?.setAttribute('open', '');
    if (id.startsWith('module-')) document.getElementById('navModules')?.setAttribute('open', '');
    if (id.startsWith('tech-')) document.getElementById('navTechnical')?.setAttribute('open', '');
  }

  function showView(id) {
    if (!id) id = DEFAULT_VIEW;
    const panel = document.querySelector('.view-panel[data-view="' + id + '"]');
    if (!panel) {
      id = DEFAULT_VIEW;
    }
    panels().forEach(p => {
      const on = p.getAttribute('data-view') === id;
      p.classList.toggle('is-active', on);
      p.hidden = !on;
    });
    const title = document.getElementById('viewTitle');
    const active = document.querySelector('.view-panel[data-view="' + id + '"]');
    if (title && active) {
      const h = active.querySelector('.view-header h1, .view-header h2');
      title.textContent = h ? h.textContent : 'Winbook MVP';
    }
    setActiveNav(id);
    if (id === 'features') renderFeatureList();
    if (window.mermaid) {
      setTimeout(() => {
        document.querySelectorAll('.view-panel.is-active .mermaid-wrap pre.mermaid').forEach(el => {
          el.removeAttribute('data-processed');
        });
        mermaid.run({ querySelector: '.view-panel.is-active .mermaid-wrap pre.mermaid' }).catch(() => {});
      }, 80);
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function parseHash() {
    const h = (location.hash || '').replace(/^#/, '');
    if (h.startsWith('view/')) return h.slice(5);
    if (h.startsWith('file-')) {
      const key = h.replace('file-', '');
      const map = {
        overview: 'tech-overview', epics: 'tech-epics', features: 'tech-features',
        team: 'tech-team', timeline: 'tech-timeline', phase0: 'tech-phase0',
        phase1: 'tech-phase1', assumptions: 'tech-assumptions', risks: 'tech-risks',
        roadmap: 'tech-roadmap-doc', cost: 'tech-cost-appendix'
      };
      return map[key] || 'tech-' + key;
    }
    return h || DEFAULT_VIEW;
  }

  function navigate(id, push) {
    if (push !== false) {
      history.replaceState(null, '', '#view/' + id);
    }
    showView(id);
    document.querySelector('.sidebar')?.classList.remove('open');
  }

  window.addEventListener('hashchange', () => navigate(parseHash(), false));

  document.addEventListener('click', e => {
    const a = e.target.closest('[data-nav]');
    if (a) {
      e.preventDefault();
      navigate(a.getAttribute('data-nav'));
    }
  });

  document.getElementById('showTechNav')?.addEventListener('click', () => {
    const t = document.getElementById('navTechnical');
    if (t) { t.open = true; t.scrollIntoView({ block: 'nearest' }); }
  });

  document.getElementById('navMvp')?.setAttribute('open', '');

  const themeBtn = document.getElementById('themeToggle');
  const saved = localStorage.getItem('nsc-doc-theme');
  if (saved) root.setAttribute('data-theme', saved);
  themeBtn?.addEventListener('click', () => {
    const next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    localStorage.setItem('nsc-doc-theme', next);
    themeBtn.textContent = next === 'dark' ? 'Light' : 'Dark';
    if (window.mermaid) {
      document.querySelectorAll('.mermaid-wrap pre.mermaid').forEach(el => el.removeAttribute('data-processed'));
      const dark = next === 'dark';
      mermaid.initialize({ startOnLoad: false, theme: dark ? 'dark' : 'neutral', securityLevel: 'loose' });
      mermaid.run({ querySelector: '.mermaid-wrap pre.mermaid' }).catch(() => {});
    }
  });
  if (root.getAttribute('data-theme') === 'dark' && themeBtn) themeBtn.textContent = 'Light';

  document.getElementById('menuToggle')?.addEventListener('click', () => {
    document.querySelector('.sidebar')?.classList.toggle('open');
  });

  /* Feature list — lazy render by epic */
  let featureCache = null;
  function getFeatures() {
    if (featureCache) return featureCache;
    const el = document.getElementById('featureData');
    if (!el) return [];
    try { featureCache = JSON.parse(el.textContent); } catch (e) { featureCache = []; }
    return featureCache;
  }

  function renderFeatureList() {
    const host = document.getElementById('featureList');
    const countEl = document.getElementById('featureCount');
    if (!host) return;
    const q = (document.getElementById('featureSearch')?.value || '').trim().toLowerCase();
    const epicF = document.getElementById('featureFilterEpic')?.value || '';
    const modF = document.getElementById('featureFilterModule')?.value || '';
    const phaseF = document.getElementById('featureFilterPhase')?.value || '';
    const items = getFeatures().filter(f => {
      if (epicF && f.epic !== epicF) return false;
      if (modF && f.module !== modF) return false;
      if (phaseF === 'MVP' && f.phase !== 'MVP') return false;
      if (phaseF === 'Phase 2' && f.phase === 'MVP') return false;
      if (q) {
        const blob = (f.id + ' ' + f.name + ' ' + f.desc + ' ' + f.epic).toLowerCase();
        if (!blob.includes(q)) return false;
      }
      return true;
    });
    const byEpic = {};
    items.forEach(f => { (byEpic[f.epic] = byEpic[f.epic] || []).push(f); });
    const epics = Object.keys(byEpic).sort();
    host.innerHTML = epics.length ? epics.map(ep => {
      const list = byEpic[ep].map(f =>
        '<div class="feat-row">' +
        '<span class="feat-id">' + f.id + '</span>' +
        '<span class="feat-name">' + f.name + '</span>' +
        '<span class="feat-meta">' + f.module + (f.phase ? ' · ' + f.phase : '') + '</span>' +
        '</div>'
      ).join('');
      return '<details class="epic-group" open><summary><span>' + ep + '</span><span class="epic-count">' + byEpic[ep].length + '</span></summary><div class="feat-rows">' + list + '</div></details>';
    }).join('') : '<p class="view-hint">Không có tính năng khớp bộ lọc.</p>';
    if (countEl) countEl.textContent = items.length + ' / ' + getFeatures().length;
  }

  ['featureSearch','featureFilterEpic','featureFilterModule','featureFilterPhase'].forEach(id => {
    document.getElementById(id)?.addEventListener('input', renderFeatureList);
    document.getElementById(id)?.addEventListener('change', renderFeatureList);
  });

  /* Sidebar nav search */
  document.getElementById('navSearch')?.addEventListener('input', e => {
    const q = e.target.value.trim().toLowerCase();
    document.querySelectorAll('.side-nav .nav-item[data-nav]').forEach(a => {
      const label = (a.querySelector('.nav-label')?.textContent || '').toLowerCase();
      a.style.display = !q || label.includes(q) ? '' : 'none';
    });
    if (q) {
      document.querySelectorAll('.nav-expand').forEach(d => { d.open = true; });
    }
  });

  navigate(parseHash(), false);
})();
"""
