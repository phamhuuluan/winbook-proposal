# Overview

## 1. Mục tiêu dự án

Xây dựng **nền tảng học tập và thương mại số Winbook**: tài khoản & phân quyền, cây kiến thức, quản trị nội dung, khóa học, video với kiểm soát truy cập (MVP), ngân hàng câu hỏi, engine thi & luyện, cá nhân hóa rule-based, thương mại điện tử, hỗ trợ khách hàng và admin vận hành.

### Giá trị kinh doanh MVP

- Học sinh: đăng ký, học video, làm bài, nhận gợi ý ôn luyện, mua khóa/sách/credit.
- Vận hành: admin quản trị nội dung, khóa học, mã cào, đơn hàng, báo cáo tổng quan.
- Doanh thu: checkout VNPay/VietQR, mở quyền học sau thanh toán, mã kích hoạt sách giấy.

## 2. Phạm vi MVP

| Phân loại | Module | Function |
| --- | --- | --- |
| **MVP (giai đoạn 1)** | M01–M11, M15 | **238** |
| Post-MVP Phase 2 | M12 CRM, M13 MKT, M14 AFF, M16 DOC | 106 (backlog, re-estimate khi kick-off) |
| Phase 3 / Future | M17 CMT (full), M18–M20 | 12 |

Baseline gói MVP: **238 function** trong 12 module (M01–M11, M15). **106 function** thuộc M12–M16 dự kiến **Phase 2** — ranh giới module/function có thể rà soát khi kick-off từng giai đoạn. Chi tiết: mục Danh sách tính năng.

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
| Phase 0 — Discovery | **1 tuần** | Scope baseline, 3 POC (secure streaming, Knowledge Tree, Auth), sandbox payment |
| Phase 1 — MVP build | **10 tuần** | 12 module MVP trên staging |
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
