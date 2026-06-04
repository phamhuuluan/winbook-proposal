# Winbook — Implementation Proposal

Đề xuất triển khai nền tảng **Winbook Web MVP**.

**Proposal portal (web):** [`index.html`](../../index.html) ở root repo — build: `python3 scripts/build_nsc_explainer_html.py`

## Tóm tắt đề xuất

| Hạng mục | Giá trị |
| --- | --- |
| Phạm vi MVP | **238 function** / **12 module** (M01–M11, M15) |
| Tổng tính năng trong phạm vi sản phẩm | 380 (106 tính năng Phase 2 trong backlog) |
| Timeline development | **1 tuần** Discovery + **10 tuần** build song song |
| UAT & Go-live | Tuần 9–10; hardening 2 tuần sau MVP feature-complete |
| Development Team | **6.5 FTE** tinh gọn (full-stack, 1 Tech Lead) |
| Phí triển khai (engineering) | **$28,440 USD** (316 MD × $90/MD) |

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
