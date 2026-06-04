# Sprint Timeline

## Roadmap MVP — 10 tuần development

**Phase 0:** 1 tuần (trước W1). **Phase 1:** W1–W10 (5 sprint × 2 tuần). **Release:** UAT W9–10, Go-live sau sign-off.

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
| **MVP Feature-complete** | W10 | 238 function AC đạt trên staging |
| **UAT sign-off** | W10+2 | Winbook ký checklist acceptance criteria |
| **Go-live** | Sau UAT | Production smoke pass |

### Mapping feature → sprint

Chi tiết từng **Function ID**: bảng Danh sách tính năng (cột Epic, Phase). Lịch module: bảng Epic.
