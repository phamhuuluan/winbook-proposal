# Epics

## Epic map — module MVP

Epic **EP-Mxx** map 1:1 module sản phẩm. **EP-00** Discovery, **EP-CC** cross-cutting, **EP-GL** release.

### MVP Epics (giai đoạn 1)

| Epic | Module | Business Objective | Scope (tóm tắt) | Dependency | Priority | Tuần | Est. MD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EP-M01 | M01 ACC Account & Permission | Định danh & truy cập an toàn | 11 function MVP | Không | Must-have | W1-W2 | 28 |
| EP-M02 | M02 KNW Knowledge Tree | Chuẩn hóa taxonomy nội dung | 15 function MVP | M01 ACC | Must-have | W1-W3 | 48 |
| EP-M03 | M03 CMS Content Workflow | Kiểm soát publish nội dung | 12 function MVP | M01, M02 | Should-have | W2-W3 | 24 |
| EP-M04 | M04 ADM Admin & System setting | Vận hành & báo cáo tổng quan | 17 function MVP | M01 + data modules | Must-have | W9-W10 | 40 |
| EP-M05 | M05 CRS Course Catalog & Course Structure | Catalog & cấu trúc khóa học | 18 function MVP | M01, M02, M03 | Must-have | W3-W4 | 44 |
| EP-M06 | M06 ACT Activation Code / Mã cào | Mã cào & entitlement | 22 function MVP | M01, M05, M11 | Must-have | W4-W5 | 36 |
| EP-M07 | M07 VID Video Player | Video — kiểm soát truy cập & streaming MVP | 24 function MVP | M01, M05 | Must-have | W5-W7 | 52 |
| EP-M08 | M08 QB Question Bank | Ngân hàng câu hỏi | 24 function MVP | M01, M02, M03 | Must-have | W3-W5 | 48 |
| EP-M09 | M09 EXM Exam Engine | Thi & luyện + credit | 30 function MVP | M01, M02, M08 | Must-have | W5-W7 | 56 |
| EP-M10 | M10 LRN Personalization Rule-based | Gợi ý rule-based | 24 function MVP | M02, M05, M08, M09 | Must-have | W8-W9 | 32 |
| EP-M11 | M11 COM E-commerce | Bán hàng & thanh toán | 29 function MVP | M01, M05, M06 | Must-have | W7-W9 | 48 |
| EP-M15 | M15 SUP Support | Kênh hỗ trợ | 12 function MVP | M01, M04 | Should-have | W9-W10 | 16 |

### Post-MVP (Phase 2+)

| Epic | Module | Giai đoạn | Business Objective | Trạng thái |
| --- | --- | --- | --- | --- |
| EP-M12 | M12 CRM | Phase 2 | CRM data | Backlog |
| EP-M13 | M13 MKT | Phase 2 | Marketing automation | Backlog |
| EP-M14 | M14 AFF | Phase 2 | Affiliate | Backlog |
| EP-M16 | M16 DOC | Phase 2 | Document library | Backlog |
| EP-M17 | M17 CMT | Phase 3 | Community | Backlog |
| EP-M18 | M18 PAPP | Future | Parent app | Backlog |
| EP-M19 | M19 TCH | Future | Teacher marketplace | Backlog |
| EP-M20 | M20 AI | Future | Advanced AI | Backlog |

## EP-00 — Discovery & technical spike

| Mục tiêu | Deliverable |
| --- | --- |
| Khóa scope gói (238 function) | Baseline ký với Product Owner |
| POC secure streaming (M07) | 1 video play + watermark + entitlement trên web |
| POC Knowledge Tree (M02) | CRUD + selector performance |
| POC Auth (M01) | Google SSO + session + device limit |
| Sandbox VNPay/VietQR | Thanh toán test end-to-end |

## EP-CC — Cross-cutting (xuyên sprint)

Privacy NĐ 13 (consent, xóa tài khoản), security baseline, load test đỉnh kỳ thi, CI/CD, observability.

## EP-GL — Release

UAT checklist theo acceptance criteria, staging sign-off, production deploy, hyper-care 2 tuần.
