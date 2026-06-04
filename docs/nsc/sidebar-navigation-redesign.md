# Sidebar Navigation — Báo cáo thiết kế lại

Tài liệu này mô tả sidebar **hiện tại**, **đề xuất mới**, lý do thay đổi và **mapping** tới nguồn BRD Ver4 / `docs/nsc`. Không thêm module, epic hay feature ngoài tài liệu.

---

## 1. Sidebar hiện tại (trước redesign)

| Vấn đề | Mô tả |
|--------|--------|
| Cấu trúc | Giống file tree: nhiều `📁`, 3–4 cấp (MVP → Business Modules → Account → M01…) |
| Visual | Mọi mục cùng trọng số; icon emoji lẫn lộn |
| Technical | 13 mục phẳng trong một folder «Technical» |
| Header | Chỉ «Winbook MVP» + «Information Architecture» |
| Nguồn | Nhóm Account/Learning/… là **nhóm điều hướng UI**, không phải module BRD (dễ hiểu nhầm là module mới) |

### Cây menu cũ (rút gọn)

```
📊 Overview
📁 MVP
  ├─ Scope / Timeline / Cost
📁 Business Modules
  ├─ 📁 Account → M01…
  ├─ 📁 Learning → M02, M05…
  ├─ … (7 nhóm UI)
📁 Features
📁 Infrastructure
📁 Roadmap
🎬 Video MVP
📁 Technical (13 items phẳng)
📖 Thuật ngữ / ❓ FAQ
```

---

## 2. Sidebar mới (đề xuất)

Nguyên tắc: **tối đa 2 cấp** (Section label → mục hoặc nhóm mở rộng → mục con). Icon **outline SVG**, không emoji folder.

### PROJECT

| Menu | `data-view` | Nguồn |
|------|-------------|--------|
| Overview | `overview` | Dashboard tổng hợp (số liệu từ `01-overview.md`, BRD Ver4, `nsc_table_utils`) |

### PLANNING

| Menu | `data-view` | Nguồn |
|------|-------------|--------|
| MVP › Scope | `mvp-scope` | `01-overview.md` §2 Phạm vi MVP (238 fn, M01–M11, M15) |
| MVP › Timeline | `mvp-timeline` | `01-overview.md` §4; `06-sprint-timeline.md` |
| MVP › Cost | `mvp-cost` | Bảng giá / `12-roadmap-cost-model.md`; `07-proposed-cost.md` (phụ lục → Technical) |
| Product Roadmap | `roadmap` | `12-roadmap-cost-model.md` (view business) |

### PRODUCT

| Menu | `data-view` | Nguồn |
|------|-------------|--------|
| Module Map | `modules` | Lưới module — `_MODULES_RAW` khớp BRD M01–M11, M15 (`01-overview.md` §2) |
| Modules (BRD) › *từng module* | `module-{slug}` | Mỗi dòng `_MODULES_RAW` (không tạo mã module mới) |
| Features | `features` | `04-features.md` (380 Function, Epic EP-M01…) |
| Video Delivery | `video` | `13-video-delivery-mvp.md` |
| Infrastructure | `infrastructure` | Hạ tầng Bizfly / scale (`01-overview.md` §5; section build INFRA_STAGES) |

*Lưu ý:* Các view `business-{account|learning|…}` vẫn tồn tại trên site (liên kết từ Module Map), **không** xuất hiện trên sidebar để tránh nhầm với module BRD.

### TECHNICAL (một khối thu gọn, mặc định đóng)

| Nhóm con (nhãn, không phải cấp 3) | Menu | `data-view` | File `docs/nsc` |
|-----------------------------------|------|-------------|-----------------|
| **Architecture** | Stack & Overview | `tech-overview` | `01-overview.md` |
| | System Flows | `tech-diagrams` | Luồng build (học / thanh toán) |
| **Delivery & Planning** | Epics | `tech-epics` | `02-epics.md` |
| | Sprint Timeline | `tech-timeline` | `06-sprint-timeline.md` |
| | Phase 0 — Discovery | `tech-phase0` | `08-phase-0.md` |
| | Phase 1 — Build | `tech-phase1` | `09-phase-1.md` |
| | Team Structure | `tech-team` | `03-team-structure.md` |
| **BRD Detail** | Function Catalog | `tech-features` | `04-features.md` (bảng đầy đủ) |
| | Roadmap Model | `tech-roadmap-doc` | `12-roadmap-cost-model.md` |
| | Cost Appendix | `tech-cost-appendix` | `07-proposed-cost.md` |
| **Risk & Quality** | Assumptions | `tech-assumptions` | `05-assumptions.md` |
| | Risks & Mitigation | `tech-risks` | `10-risks-mitigation.md` |
| | Case Study | `tech-casestudy` | `11-case-study.md` |

### REFERENCE

| Menu | `data-view` | Nguồn |
|------|-------------|--------|
| FAQ | `faq` | FAQ build-in (glossary use cases) |
| Glossary | `glossary` | Thuật ngữ `GLOSSARY` trong build script |

### Không có trên sidebar (vẫn có view nếu cần)

| View | Lý do |
|------|--------|
| `00-proposal-cover.md` | Trang bìa — không điều hướng proposal portal |
| `business-*` | Nhóm UI trên Module Map, không phải entity BRD |

---

## 3. Lý do thay đổi

1. **Phân tầng theo vai trò đọc:** Executive (PROJECT) → Kế hoạch (PLANNING) → Sản phẩm (PRODUCT) → Kỹ thuật (TECHNICAL) → Tra cứu (REFERENCE).
2. **Bỏ cây 3–4 tầng:** Chỉ BRD module ở cấp 2 dưới «Modules (BRD)»; bỏ Account/Learning khỏi sidebar.
3. **Technical gom nhóm:** Architecture / Delivery & Planning / BRD Detail / Risk & Quality — cùng nguồn file, dễ quét.
4. **Header portal:** BRD Ver4, phase timeline, progress bar theo tuần thực tế (`WEEKS_DISCOVERY`, `WEEKS_DEV`, UAT).
5. **Visual:** Section title, nav item, active state, compact density — gần Linear / Stripe Docs.

---

## 4. Mapping view ↔ file (đầy đủ)

| View ID | File / Section |
|---------|----------------|
| `overview` | Tổng hợp build |
| `mvp-scope` | `01-overview.md` |
| `mvp-timeline` | `01-overview.md`, `06-sprint-timeline.md` |
| `mvp-cost` | Cost dashboard / BRD |
| `roadmap` | `12-roadmap-cost-model.md` |
| `modules` | `_MODULES_RAW` |
| `module-*` | `_MODULES_RAW` từng module |
| `features` | `04-features.md` |
| `video` | `13-video-delivery-mvp.md` |
| `infrastructure` | Section hạ tầng build |
| `tech-overview` | `01-overview.md` |
| `tech-diagrams` | Flow diagrams build |
| `tech-epics` | `02-epics.md` |
| `tech-timeline` | `06-sprint-timeline.md` |
| `tech-phase0` | `08-phase-0.md` |
| `tech-phase1` | `09-phase-1.md` |
| `tech-team` | `03-team-structure.md` |
| `tech-features` | `04-features.md` |
| `tech-roadmap-doc` | `12-roadmap-cost-model.md` |
| `tech-cost-appendix` | `07-proposed-cost.md` |
| `tech-assumptions` | `05-assumptions.md` |
| `tech-risks` | `10-risks-mitigation.md` |
| `tech-casestudy` | `11-case-study.md` |
| `glossary` | `GLOSSARY` |
| `faq` | `FAQ` build |

---

*Báo cáo sinh cùng redesign sidebar — `scripts/nsc_ia_ui.py`.*
