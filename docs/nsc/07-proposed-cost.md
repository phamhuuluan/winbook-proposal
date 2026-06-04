# Proposed Cost

## Cost model (BRD Ver4)

| Hạng mục | Giá trị |
| --- | --- |
| **Giai đoạn 1 — MVP** | **~$30,000 USD** (engineering, QA, PM tối thiểu, deployment, ~10 tuần) |
| **Tổng roadmap sản phẩm (BRD)** | **≈ 1,400,000,000 VND** (MVP + Phase 2/3/Future — **không chỉ MVP**) |

Phí engineering **$28,440** (**316 MD × $90/MD**) nằm trong gói MVP mục tiêu. Effort map theo **238 function / 12 module** — chỉ scope BRD, không thêm hạng mục ngoài BRD.

Chi tiết roadmap theo Epic/Function: mục **Roadmap & Cost Model (BRD)** trong bộ proposal.

## 1. Đơn giá vai trò (USD)

| Vai trò | FTE | $90/MD | MD | Thành tiền (USD) |
| --- | --- | --- | --- | --- |
| Tech Lead / Architect | 1.0 × 11 tuần | 90 | 55 | 4,950 |
| Senior Full-stack ×2 | 2.0 × 10 tuần | 90 | 100 | 9,000 |
| Full-stack ×2 | 2.0 × 10 tuần | 90 | 100 | 9,000 |
| Product Owner / BA | 0.5 × 11 tuần | 90 | 28 | 2,520 |
| QA Engineer | 0.5 × 8 tuần | 90 | 20 | 1,800 |
| DevOps | 0.25 × 11 tuần | 90 | 14 | 1,260 |
| **Tổng engineering** | **~6.5 FTE** | | **316** | **$28,440** |

*Hạ tầng cloud, content production, marketing: Winbook chi trực tiếp cho vendor (Bizfly, Cloudflare, …). Chi tiết video MVP: `13-video-delivery-mvp.md`.*

## 2. Phân bổ theo phase

| Phase | Tuần | MD | Cost (USD) |
| --- | --- | --- | --- |
| Phase 0 — Discovery & POC | 1 | 24 | 2,160 |
| Phase 1 — MVP build | 10 | 256 | 23,040 |
| UAT, Go-live, Hyper-care | 2 | 36 | 3,300 |
| **Tổng** | **13** | **316** | **$28,440** |

## 3. Cơ cấu thanh toán (đề xuất)

| Milestone | Thời điểm | % | USD | Điều kiện |
| --- | --- | --- | --- | --- |
| M1 — Kick-off | Ký HĐ | 20% | 5,700 | Team mobilized, scope baseline signed |
| M2 — Foundation | Cuối W2 | 15% | 4,275 | M01+M02 staging, POC documented |
| M3 — Learning core | Cuối W6 | 30% | 8,550 | Video secure streaming + Exam + QB demo |
| M4 — MVP complete | Cuối W10 | 25% | 7,125 | 238 function AC on staging, UAT start |
| M5 — Go-live | Sau UAT | 10% | 2,850 | Production live, smoke pass |
| **Tổng** | | **100%** | **$28,440** | |

## 4. Phân tích cấu phần (tham chiếu thương lượng)

| Hạng mục | Ghi chú phân tích | Đề xuất |
| --- | --- | --- |
| Timeline dev | Rút nhờ track song song, POC sớm | **10 tuần** build |
| Team | Full-stack, TL kiêm kiến trúc | **6.5 FTE** |
| Ceremony | Tối giản overhead quản lý | Standup + review ngắn |
| Phí engineering | Blended **$90/MD**, fixed theo milestone | **$28,440** |
| Phạm vi baseline | 238 function, 12 module — điều chỉnh qua CR | Xem Danh sách tính năng |
