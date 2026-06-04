#!/usr/bin/env python3
"""Rebuild docs/nsc as standalone Winbook Implementation Proposal (BRD Ver4)."""
from __future__ import annotations

from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
import sys

if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from nsc_table_utils import (
    ENG_FEE_USD,
    ENG_MD_TOTAL,
    ENG_RATE_USD,
    MVP_TARGET_USD,
    ROADMAP_TOTAL_VND,
)

ROOT = Path(__file__).resolve().parents[1]
NSC = ROOT / "docs" / "nsc"

ENG_MD = ENG_MD_TOTAL
RATE = ENG_RATE_USD
ENG_TOTAL_USD = ENG_FEE_USD
WEEKS_DEV = 10
WEEKS_DISCOVERY = 1

MVP_MODULES = [
    ("M01 ACC", "Account & Permission", 11, "Foundation"),
    ("M02 KNW", "Knowledge Tree", 15, "Foundation"),
    ("M03 CMS", "Content Workflow", 12, "Foundation"),
    ("M04 ADM", "Admin & System setting", 17, "Foundation"),
    ("M05 CRS", "Course Catalog & Course Structure", 18, "Learning Core"),
    ("M06 ACT", "Activation Code / Mã cào", 22, "Learning Core"),
    ("M07 VID", "Video Player", 24, "Learning Core"),
    ("M08 QB", "Question Bank", 24, "Learning Core"),
    ("M09 EXM", "Exam Engine", 30, "Learning Core"),
    ("M10 LRN", "Personalization Rule-based", 24, "Learning Core"),
    ("M11 COM", "E-commerce", 29, "Business Core"),
    ("M15 SUP", "Support", 12, "Business Core"),
]
MVP_FN = sum(x[2] for x in MVP_MODULES)  # 238 — 12 module cam kết gói triển khai
MVP_BRD_PHASE = 344  # toàn BRD gắn Phase=MVP (106 thuộc M12–M16 → Phase 2)


def w(name: str, body: str):
    (NSC / name).write_text(body.strip() + "\n", encoding="utf-8")


def main():
    w("README.md", f"""# Winbook — Implementation Proposal

Đề xuất triển khai nền tảng **Winbook Web MVP**.

## Tóm tắt đề xuất

| Hạng mục | Giá trị |
| --- | --- |
| Phạm vi MVP | **{MVP_FN} function** / **12 module** (M01–M11, M15) |
| Tổng tính năng trong phạm vi sản phẩm | 380 (106 tính năng Phase 2 trong backlog) |
| Timeline development | **{WEEKS_DISCOVERY} tuần** Discovery + **{WEEKS_DEV} tuần** build song song |
| UAT & Go-live | Tuần 9–10; hardening 2 tuần sau MVP feature-complete |
| Development Team | **6.5 FTE** tinh gọn (full-stack, 1 Tech Lead) |
| Phí triển khai (engineering) | **${ENG_TOTAL_USD:,} USD** ({ENG_MD} MD × ${RATE}/MD) |

## Nội dung proposal

1. Tổng quan — mục tiêu, phạm vi, stack, kiến trúc
2. Epic — gói công việc theo module
3. Cơ cấu nhân sự
4. Danh sách tính năng (380)
5. Giả định & ràng buộc
6. Lịch triển khai MVP
7. Chi phí đề xuất
8. Phase 0 — Discovery
9. Phase 1 — Build
10. Rủi ro & giảm thiểu
11. Tham chiếu triển khai
""")

    w("00-proposal-cover.md", """# Winbook Web Platform

## Implementation Proposal — MVP Release

**Prepared for:** Winbook / WinEdu  
**Document set:** Implementation Proposal  
**Release target:** MVP — 12 module web

---

*Nội dung chi tiết: Overview, Epics, Features, Timeline, Cost.*
""")

    w("01-overview.md", f"""# Overview

## 1. Mục tiêu dự án

Xây dựng **nền tảng học tập và thương mại số Winbook**: tài khoản & phân quyền, cây kiến thức, quản trị nội dung, khóa học, video với kiểm soát truy cập (MVP), ngân hàng câu hỏi, engine thi & luyện, cá nhân hóa rule-based, thương mại điện tử, hỗ trợ khách hàng và admin vận hành.

### Giá trị kinh doanh MVP

- Học sinh: đăng ký, học video, làm bài, nhận gợi ý ôn luyện, mua khóa/sách/credit.
- Vận hành: admin quản trị nội dung, khóa học, mã cào, đơn hàng, báo cáo tổng quan.
- Doanh thu: checkout VNPay/VietQR, mở quyền học sau thanh toán, mã kích hoạt sách giấy.

## 2. Phạm vi MVP

| Phân loại | Module | Function |
| --- | --- | --- |
| **MVP (giai đoạn 1)** | M01–M11, M15 | **{MVP_FN}** |
| Post-MVP Phase 2 | M12 CRM, M13 MKT, M14 AFF, M16 DOC | 106 (backlog, re-estimate khi kick-off) |
| Phase 3 / Future | M17 CMT (full), M18–M20 | 12 |

Baseline gói MVP: **{MVP_FN} function** trong 12 module (M01–M11, M15). **{MVP_BRD_PHASE - MVP_FN} function** thuộc M12–M16 dự kiến **Phase 2** — ranh giới module/function có thể rà soát khi kick-off từng giai đoạn. Chi tiết: mục Danh sách tính năng.

## 3. Nguyên tắc triển khai

| Nguyên tắc | Mô tả |
| --- | --- |
| Phạm vi đã thống nhất | Mọi thay đổi nghiệp vụ qua change request và cập nhật baseline |
| Song song | 3–4 track dev: Foundation / Learning / Commerce / Ops |
| Demo sớm | Cuối tuần 4: học sinh xem khóa + làm bài; tuần 7: video kiểm soát truy cập + thi; tuần 10: mua & admin |
| Tinh gọn | Team 6.5 FTE, ceremony tối thiểu, Tech Lead kiêm kiến trúc |
| Hiệu suất | Full-stack dev, component dùng chung, AI-assisted dev (~30% productivity) |

## 4. Timeline tổng thể

| Giai đoạn | Thời lượng | Kết quả |
| --- | --- | --- |
| Phase 0 — Discovery | **{WEEKS_DISCOVERY} tuần** | Scope baseline, 3 POC (secure streaming, Knowledge Tree, Auth), sandbox payment |
| Phase 1 — MVP build | **{WEEKS_DEV} tuần** | 12 module MVP trên staging |
| UAT & Go-live | **Tuần 9–10** + 2 tuần hardening | Demo nghiệp vụ, production, hyper-care ngắn |

## 5. Kiến trúc & công nghệ

| Layer | Lựa chọn | Phục vụ module |
| --- | --- | --- |
| Frontend | Next.js 15, React 19, shadcn/ui (học sinh), Mantine 7 (admin) | M01–M11, M15, M04 |
| Backend | NestJS 11, Prisma 7, PostgreSQL 17 | Toàn bộ nghiệp vụ |
| DB extensions | `ltree`, `pg_trgm`, `pgcrypto` | M02 KNW, search, PII |
| Video | Bizfly Object Storage + signed URL + HLS player + watermark (MVP); streaming platform khi scale | M07 VID |
| Queue | BullMQ | M07 progress, M09 chấm điểm, M11 webhook |
| Payment | VNPay + VietQR | M11 COM |

```mermaid
flowchart TB
  subgraph client [Client]
    WEB[Web App]
    ADM[Admin Panel]
  end
  subgraph core [Application]
    API[NestJS API]
    JOB[BullMQ Workers]
  end
  subgraph data ["Data & Media"]
    PG[(PostgreSQL)]
    CDN["Object Storage + CDN, signed URL"]
  end
  WEB --> API
  ADM --> API
  API --> PG
  API --> JOB
  API --> CDN
```

## 6. Phụ thuộc liên module (critical path)

**M01 ACC → M02 KNW → M08 QB → M09 EXM** và **M05 CRS → M07 VID → M11 COM** là hai nhánh then chốt. M04 ADM và M15 SUP triển khai khi đã có dữ liệu từ các module lõi (tuần 9–10).

Chi tiết: mục Epic và Lịch triển khai.
""")

    epic_rows = []
    epic_meta = {
        "M01 ACC": ("Định danh & truy cập an toàn", "W1-W2", "Không", "Must-have", 28),
        "M02 KNW": ("Chuẩn hóa taxonomy nội dung", "W1-W3", "M01 ACC", "Must-have", 48),
        "M03 CMS": ("Kiểm soát publish nội dung", "W2-W3", "M01, M02", "Should-have", 24),
        "M04 ADM": ("Vận hành & báo cáo tổng quan", "W9-W10", "M01 + data modules", "Must-have", 40),
        "M05 CRS": ("Catalog & cấu trúc khóa học", "W3-W4", "M01, M02, M03", "Must-have", 44),
        "M06 ACT": ("Mã cào & entitlement", "W4-W5", "M01, M05, M11", "Must-have", 36),
        "M07 VID": ("Video — kiểm soát truy cập & streaming MVP", "W5-W7", "M01, M05", "Must-have", 52),
        "M08 QB": ("Ngân hàng câu hỏi", "W3-W5", "M01, M02, M03", "Must-have", 48),
        "M09 EXM": ("Thi & luyện + credit", "W5-W7", "M01, M02, M08", "Must-have", 56),
        "M10 LRN": ("Gợi ý rule-based", "W8-W9", "M02, M05, M08, M09", "Must-have", 32),
        "M11 COM": ("Bán hàng & thanh toán", "W7-W9", "M01, M05, M06", "Must-have", 48),
        "M15 SUP": ("Kênh hỗ trợ", "W9-W10", "M01, M04", "Should-have", 16),
    }
    post = [
        ("M12 CRM", "Phase 2", "CRM data", "Backlog"),
        ("M13 MKT", "Phase 2", "Marketing automation", "Backlog"),
        ("M14 AFF", "Phase 2", "Affiliate", "Backlog"),
        ("M16 DOC", "Phase 2", "Document library", "Backlog"),
        ("M17 CMT", "Phase 3", "Community", "Backlog"),
        ("M18 PAPP", "Future", "Parent app", "Backlog"),
        ("M19 TCH", "Future", "Teacher marketplace", "Backlog"),
        ("M20 AI", "Future", "Advanced AI", "Backlog"),
    ]
    lines_ep = [
        "# Epics",
        "",
        "## Epic map — module MVP",
        "",
        "Epic **EP-Mxx** map 1:1 module sản phẩm. **EP-00** Discovery, **EP-CC** cross-cutting, **EP-GL** release.",
        "",
        "### MVP Epics (giai đoạn 1)",
        "",
        "| Epic | Module | Business Objective | Scope (tóm tắt) | Dependency | Priority | Tuần | Est. MD |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for mid, name, fn, grp in [(m[0], m[1], m[2], m[3]) for m in MVP_MODULES]:
        bo, wk, dep, pri, md = epic_meta[mid]
        lines_ep.append(
            f"| EP-{mid[:3]} | {mid} {name} | {bo} | {fn} function MVP | {dep} | {pri} | {wk} | {md} |"
        )
    lines_ep += [
        "",
        "### Post-MVP (Phase 2+)",
        "",
        "| Epic | Module | Giai đoạn | Business Objective | Trạng thái |",
        "| --- | --- | --- | --- | --- |",
    ]
    for mid, ph, bo, st in post:
        lines_ep.append(f"| EP-{mid[:3]} | {mid} | {ph} | {bo} | {st} |")
    lines_ep += [
        "",
        "## EP-00 — Discovery & technical spike",
        "",
        "| Mục tiêu | Deliverable |",
        "| --- | --- |",
        f"| Khóa scope gói ({MVP_FN} function) | Baseline ký với Product Owner |",
        "| POC secure streaming (M07) | 1 video play + watermark + entitlement trên web |",
        "| POC Knowledge Tree (M02) | CRUD + selector performance |",
        "| POC Auth (M01) | Google SSO + session + device limit |",
        "| Sandbox VNPay/VietQR | Thanh toán test end-to-end |",
        "",
        "## EP-CC — Cross-cutting (xuyên sprint)",
        "",
        "Privacy NĐ 13 (consent, xóa tài khoản), security baseline, load test đỉnh kỳ thi, CI/CD, observability.",
        "",
        "## EP-GL — Release",
        "",
        "UAT checklist theo acceptance criteria, staging sign-off, production deploy, hyper-care 2 tuần.",
    ]
    w("02-epics.md", "\n".join(lines_ep))

    w("03-team-structure.md", f"""# Team Structure

## Cơ cấu Development Team — tinh gọn cho MVP {WEEKS_DEV} tuần

Mô hình **6.5 FTE**: ưu tiên full-stack, giảm handoff, Tech Lead kiêm Solution Architect. Không tách PM riêng full-time — gộp điều phối vào Product Owner/BA.

| Vai trò | FTE | Trách nhiệm | Allocation |
| --- | --- | --- | --- |
| **Tech Lead / Architect** | 1.0 | Kiến trúc monorepo, schema DB, review PR, POC secure streaming/payment, quyết định kỹ thuật module M07/M09/M11 | Full-time |
| **Senior Full-stack Developer** ×2 | 2.0 | Track Learning (M02, M05, M07, M08, M09) và Track Commerce (M06, M10, M11); API + UI cùng module | Full-time |
| **Full-stack Developer** ×2 | 2.0 | Track Foundation (M01, M03) + Admin (M04, M15); component admin dùng chung | Full-time |
| **Product Owner / BA** | 0.5 | Yêu cầu → AC, ưu tiên backlog, demo sprint, UAT coordination với Winbook | Part-time |
| **QA Engineer** | 0.5 | Test plan theo epic, regression sprint, UAT support; automation happy-path CI | Part-time (tăng 0.75 W8–W10) |
| **DevOps Engineer** | 0.25 | Bizfly + CI/CD + staging/prod, Cloudflare, monitoring cơ bản | Part-time |

**Capacity:** ~32 MD/tuần × {WEEKS_DEV} tuần ≈ **{ENG_MD} MD** (phù hợp phí ${ENG_TOTAL_USD:,}).

### Đa nhiệm & giảm overhead

| Cách làm | Lợi ích |
| --- | --- |
| Daily standup 15 phút (không sprint ceremony dài) | Giữ nhịp, không tốn ½ ngày/tuần |
| Tech Lead review tập trung 2 buổi/tuần | Chất lượng không cần thêm SA |
| Definition of Done = AC đã thống nhất + staging demo | Tránh gold-plating |
| Designer hỗ trợ theo đợt (không FTE) | UI theo design system có sẵn |

### RACI rút gọn

| Hoạt động | Tech Lead | Full-stack | PO/BA | QA | Winbook |
| --- | --- | --- | --- | --- | --- |
| Scope / yêu cầu | C | I | R/A | I | A |
| Development | A | R | C | I | I |
| UAT | C | I | R | R | A |
| Go-live | R | C | R | R | A |
""")

    w("05-assumptions.md", f"""# Assumptions

## Giả định & ràng buộc

| Nhóm | Giả định | Chi tiết |
| --- | --- | --- |
| Scope | Baseline MVP đã thống nhất | {MVP_FN} function / 12 module; điều chỉnh qua thương lượng scope hoặc change request |
| Content | Winbook cung cấp content | Video, câu hỏi, template import — Development Team build pipeline |
| Payment | MVP: VNPay + VietQR | Module M11; cổng khác Post-MVP |
| Infra | Winbook thuê cloud trực tiếp | Bizfly + video storage/CDN + Cloudflare; team setup IaC |
| Legal | NĐ 13 / BVDLCN | Winbook tư vấn pháp lý; team implement privacy center cơ bản |
| Native app | Không trong MVP web | M18 PAPP = Future |
| AI/ML | Không ML thật MVP | M10 rule-based; M20 AI = Future |

## Điều kiện thành công 10 tuần

- Sandbox payment + bucket/credential video storage sẵn tuần 1.
- Template import câu hỏi/khóa học khóa trước tuần 3.
- Product Owner Winbook phản hồi UAT trong 48h.
- Không thay đổi lớn phạm vi mid-sprint (chỉ CR nhỏ).
""")

    w("06-sprint-timeline.md", f"""# Sprint Timeline

## Roadmap MVP — {WEEKS_DEV} tuần development

**Phase 0:** {WEEKS_DISCOVERY} tuần (trước W1). **Phase 1:** W1–W10 (5 sprint × 2 tuần). **Release:** UAT W9–10, Go-live sau sign-off.

### Critical path

`M01 ACC → M02 KNW → M08 QB → M09 EXM` **và** `M05 CRS → M07 VID → M11 COM`

### Ma trận tuần × Epic

| Epic | W1 | W2 | W3 | W4 | W5 | W6 | W7 | W8 | W9 | W10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EP-M01 ACC | ■ | ■ |  |  |  |  |  |  |  |  |
| EP-M02 KNW | ■ | ■ | ■ |  |  |  |  |  |  |  |
| EP-M03 CMS |  | ■ | ■ |  |  |  |  |  |  |  |
| EP-M08 QB |  |  | ■ | ■ | ■ |  |  |  |  |  |
| EP-M05 CRS |  |  | ■ | ■ |  |  |  |  |  |  |
| EP-M06 ACT |  |  |  | ■ | ■ |  |  |  |  |  |
| EP-M07 VID |  |  |  |  | ■ | ■ | ■ |  |  |  |
| EP-M09 EXM |  |  |  |  | ■ | ■ | ■ |  |  |  |
| EP-M11 COM |  |  |  |  |  |  | ■ | ■ | ■ |  |
| EP-M10 LRN |  |  |  |  |  |  |  | ■ | ■ |  |
| EP-M04 ADM |  |  |  |  |  |  |  |  | ■ | ■ |
| EP-M15 SUP |  |  |  |  |  |  |  |  | ■ | ■ |
| EP-CC | ■ | ■ |  |  |  |  |  |  | ■ | ■ |

### Sprint plan

| Sprint | Tuần | Sprint Goal | Deliverable chính | Dependency |
| --- | --- | --- | --- | --- |
| **S1** | W1–W2 | Nền tảng + định danh | Monorepo, CI, M01 ACC live staging, M02 KNW schema + CRUD cơ bản | POC pass |
| **S2** | W3–W4 | Nội dung & khóa học | M03 CMS workflow, M08 QB import, M05 CRS catalog + enrollment | S1 |
| **S3** | W5–W6 | Học tập cốt lõi | M07 VID secure play, M09 EXM làm bài + chấm, M06 ACT mã cào | S2 |
| **S4** | W7–W8 | Thương mại & gợi ý | M11 COM checkout VNPay/VietQR, M10 LRN gợi ý, E2E flow | S3 |
| **S5** | W9–W10 | Vận hành + release | M04 ADM dashboard, M15 SUP, UAT, load test, **Go-live** | S4 |

### Milestone

| Mốc | Tuần | Tiêu chí |
| --- | --- | --- |
| **MVP Demo (internal)** | W4 | Đăng nhập → xem khóa → làm bài trắc nghiệm |
| **MVP Demo (business)** | W7 | + Video kiểm soát truy cập + thi thử + ma trận đề |
| **MVP Feature-complete** | W10 | {MVP_FN} function AC đạt trên staging |
| **UAT sign-off** | W10+2 | Winbook ký checklist acceptance criteria |
| **Go-live** | Sau UAT | Production smoke pass |

### Mapping feature → sprint

Chi tiết từng **Function ID**: bảng Danh sách tính năng (cột Epic, Phase). Lịch module: bảng Epic.
""")

    w("07-proposed-cost.md", f"""# Proposed Cost

## Cost model (BRD Ver4)

| Hạng mục | Giá trị |
| --- | --- |
| **Giai đoạn 1 — MVP** | **~${MVP_TARGET_USD:,} USD** (engineering, QA, PM tối thiểu, deployment, ~{WEEKS_DEV} tuần) |
| **Tổng roadmap sản phẩm (BRD)** | **≈ {ROADMAP_TOTAL_VND:,} VND** (MVP + Phase 2/3/Future — **không chỉ MVP**) |

Phí engineering **${ENG_TOTAL_USD:,}** (**{ENG_MD} MD × ${RATE}/MD**) nằm trong gói MVP mục tiêu. Effort map theo **{MVP_FN} function / 12 module** — chỉ scope BRD, không thêm hạng mục ngoài BRD.

Chi tiết roadmap theo Epic/Function: mục **Roadmap & Cost Model (BRD)** trong bộ proposal.

## 1. Đơn giá vai trò (USD)

| Vai trò | FTE | ${RATE}/MD | MD | Thành tiền (USD) |
| --- | --- | --- | --- | --- |
| Tech Lead / Architect | 1.0 × 11 tuần | {RATE} | 55 | 4,950 |
| Senior Full-stack ×2 | 2.0 × 10 tuần | {RATE} | 100 | 9,000 |
| Full-stack ×2 | 2.0 × 10 tuần | {RATE} | 100 | 9,000 |
| Product Owner / BA | 0.5 × 11 tuần | {RATE} | 28 | 2,520 |
| QA Engineer | 0.5 × 8 tuần | {RATE} | 20 | 1,800 |
| DevOps | 0.25 × 11 tuần | {RATE} | 14 | 1,260 |
| **Tổng engineering** | **~6.5 FTE** | | **{ENG_MD}** | **${ENG_TOTAL_USD:,}** |

*Hạ tầng cloud, content production, marketing: Winbook chi trực tiếp cho vendor (Bizfly, Cloudflare, …). Chi tiết video MVP: `13-video-delivery-mvp.md`.*

## 2. Phân bổ theo phase

| Phase | Tuần | MD | Cost (USD) |
| --- | --- | --- | --- |
| Phase 0 — Discovery & POC | {WEEKS_DISCOVERY} | 24 | 2,160 |
| Phase 1 — MVP build | {WEEKS_DEV} | 256 | 23,040 |
| UAT, Go-live, Hyper-care | 2 | 36 | 3,300 |
| **Tổng** | **13** | **{ENG_MD}** | **${ENG_TOTAL_USD:,}** |

## 3. Cơ cấu thanh toán (đề xuất)

| Milestone | Thời điểm | % | USD | Điều kiện |
| --- | --- | --- | --- | --- |
| M1 — Kick-off | Ký HĐ | 20% | 5,700 | Team mobilized, scope baseline signed |
| M2 — Foundation | Cuối W2 | 15% | 4,275 | M01+M02 staging, POC documented |
| M3 — Learning core | Cuối W6 | 30% | 8,550 | Video secure streaming + Exam + QB demo |
| M4 — MVP complete | Cuối W10 | 25% | 7,125 | {MVP_FN} function AC on staging, UAT start |
| M5 — Go-live | Sau UAT | 10% | 2,850 | Production live, smoke pass |
| **Tổng** | | **100%** | **${ENG_TOTAL_USD:,}** | |

## 4. Phân tích cấu phần (tham chiếu thương lượng)

| Hạng mục | Ghi chú phân tích | Đề xuất |
| --- | --- | --- |
| Timeline dev | Rút nhờ track song song, POC sớm | **{WEEKS_DEV} tuần** build |
| Team | Full-stack, TL kiêm kiến trúc | **6.5 FTE** |
| Ceremony | Tối giản overhead quản lý | Standup + review ngắn |
| Phí engineering | Blended **${RATE}/MD**, fixed theo milestone | **${ENG_TOTAL_USD:,}** |
| Phạm vi baseline | {MVP_FN} function, 12 module — điều chỉnh qua CR | Xem Danh sách tính năng |
""")

    w("08-phase-0.md", f"""# Phase 0

## Discovery & POC — {WEEKS_DISCOVERY} tuần

| ID | Hạng mục | Module | Deliverable | Owner |
| --- | --- | --- | --- | --- |
| P0-1 | Walkthrough phạm vi & MVP baseline | ALL | Danh sách {MVP_FN} function + AC ưu tiên | Product Owner + Tech Lead |
| P0-2 | Environment & CI/CD | Platform | Staging deploy, branch policy | DevOps + Tech Lead |
| P0-3 | POC secure streaming | M07 VID | 1 video + watermark + entitlement check | Tech Lead |
| P0-4 | POC Knowledge Tree | M02 KNW | ltree schema + 1K node CRUD | Senior FS |
| P0-5 | POC Auth | M01 ACC | Google SSO + device/session | Senior FS |
| P0-6 | Payment sandbox | M11 COM | VNPay + VietQR test payment | Tech Lead |

**Exit criteria:** 3 POC pass, sandbox accounts active, sprint backlog S1 ready.
""")

    w("09-phase-1.md", f"""# Phase 1

## Build MVP — {WEEKS_DEV} tuần (song song)

Work package theo sprint. Chi tiết function: bảng Danh sách tính năng.

### Sprint 1 (W1–W2) — Foundation

| WP | Module | Deliverable | Functions (nhóm) |
| --- | --- | --- | --- |
| WP-1.1 | Platform | NestJS monorepo, Prisma, Auth.js, CI | — |
| WP-1.2 | M01 ACC | Register, login, SSO, RBAC, session, device limit | F-ACC-* |
| WP-1.3 | M02 KNW | Tree CRUD, node metadata, selector | F-KNW-001–008 |

### Sprint 2 (W3–W4) — Content & Course

| WP | Module | Deliverable |
| --- | --- | --- |
| WP-2.1 | M03 CMS | Workflow Draft/Published, audit cơ bản |
| WP-2.2 | M08 QB | 4 dạng câu MVP, import, gắn KNW |
| WP-2.3 | M05 CRS | Course/chapter/lesson, enrollment, progress |

### Sprint 3 (W5–W6) — Learning core

| WP | Module | Deliverable |
| --- | --- | --- |
| WP-3.1 | M07 VID | Upload, secure play (signed URL), progress, watermark |
| WP-3.2 | M09 EXM | Ma trận đề, làm bài, chấm, báo cáo node |
| WP-3.3 | M06 ACT | Lô mã, redeem, entitlement |

### Sprint 4 (W7–W8) — Commerce

| WP | Module | Deliverable |
| --- | --- | --- |
| WP-4.1 | M11 COM | Catalog, cart, VNPay/VietQR, order, entitlement |
| WP-4.2 | M10 LRN | Rule gợi ý, weakness report, CTA ôn luyện |

### Sprint 5 (W9–W10) — Ops & Release

| WP | Module | Deliverable |
| --- | --- | --- |
| WP-5.1 | M04 ADM | Dashboard, reports, export, audit log |
| WP-5.2 | M15 SUP | Chat widget, support form |
| WP-5.3 | EP-CC / EP-GL | Security, load test, UAT, deploy |

**Tổng effort gói:** ~256 MD trong {WEEKS_DEV} tuần (phần còn lại Phase 0 + release trong tổng {ENG_MD} MD).
""")

    w("10-risks-mitigation.md", """# Risks & Mitigation

| ID | Rủi ro | P | I | Giảm thiểu |
| --- | --- | --- | --- | --- |
| R-1 | Video egress cao / trải nghiệm mạng yếu | M | M | POC tuần 0; 1 profile HLS; nâng cấp CDN/stream khi có metric |
| R-2 | Import câu hỏi Word/LaTeX phức tạp | M | M | Template lock S1; pilot 5 file S2 |
| R-3 | Payment sandbox delay | M | M | Apply sandbox ngày 1 Phase 0 |
| R-4 | Scope creep | M | H | CR process; MVP list frozen W1 |
| R-5 | Content chưa sẵn | H | M | Winbook commit lịch content theo sprint |
| R-6 | Timeline 10 tuần | M | H | Song song 4 track; descope chỉ *gold-plate* không cut AC |

Owner: Tech Lead + Product Owner. Winbook quyết định nghiệp vụ; Development Team quyết định kỹ thuật trong phạm vi đã baseline.
""")

    w("11-case-study.md", """# Delivery References

## Tham chiếu triển khai (ẩn danh)

| Dự án | Quy mô | Kết quả liên quan Winbook |
| --- | --- | --- |
| EdTech LMS + payment VN | ~8 tháng → MVP 12 tuần | NestJS, PostgreSQL, video CDN, exam engine |
| E-commerce + entitlement | 6 tháng | VNPay, VietQR, order → course unlock |
| Content platform + secure streaming | 4 tháng | Signed URL, watermark, entitlement |

**Áp dụng cho Winbook:** monorepo, sprint song song, full-stack squad, AC-driven delivery.

*Chi tiết reference có thể bổ sung theo yêu cầu Winbook khi thương lượng hợp đồng.*
""")

    # 04-features header only
    feat = (NSC / "04-features.md").read_text(encoding="utf-8")
    header = f"""# Features

## Danh sách tính năng

**Baseline gói MVP:** {MVP_FN} function (M01–M11, M15) · **Backlog giai đoạn MVP:** {MVP_BRD_PHASE} function · **Tổng danh mục:** 380 function.

Cột Epic = EP-M01…EP-M20.

"""
    body_start = feat.find("| Epic |")
    if body_start >= 0:
        w("04-features.md", header + feat[body_start:])

    # Remove historical artifacts
    for p in ["BRD-Ver4-Gap-Analysis.md", ".baseline-nsc-pre-brd-ver4.txt"]:
        fp = NSC / p
        if fp.exists():
            fp.unlink()

    # Roadmap & validation from BRD (no invented scope)
    try:
        from brd_cost_roadmap import generate_outputs

        generate_outputs()
        print("OK — roadmap & validation from BRD")
    except Exception as e:
        print(f"WARN — brd_cost_roadmap: {e}")

    try:
        from video_delivery_mvp import write_report

        write_report()
        print("OK — video delivery MVP report")
    except Exception as e:
        print(f"WARN — video_delivery_mvp: {e}")

    print("OK — proposal docs rebuilt")


if __name__ == "__main__":
    main()
