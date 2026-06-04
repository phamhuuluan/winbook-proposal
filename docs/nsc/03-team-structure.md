# Team Structure

## Cơ cấu Development Team — tinh gọn cho MVP 10 tuần

Mô hình **6.5 FTE**: ưu tiên full-stack, giảm handoff, Tech Lead kiêm Solution Architect. Không tách PM riêng full-time — gộp điều phối vào Product Owner/BA.

| Vai trò | FTE | Trách nhiệm | Allocation |
| --- | --- | --- | --- |
| **Tech Lead / Architect** | 1.0 | Kiến trúc monorepo, schema DB, review PR, POC secure streaming/payment, quyết định kỹ thuật module M07/M09/M11 | Full-time |
| **Senior Full-stack Developer** ×2 | 2.0 | Track Learning (M02, M05, M07, M08, M09) và Track Commerce (M06, M10, M11); API + UI cùng module | Full-time |
| **Full-stack Developer** ×2 | 2.0 | Track Foundation (M01, M03) + Admin (M04, M15); component admin dùng chung | Full-time |
| **Product Owner / BA** | 0.5 | Yêu cầu → AC, ưu tiên backlog, demo sprint, UAT coordination với Winbook | Part-time |
| **QA Engineer** | 0.5 | Test plan theo epic, regression sprint, UAT support; automation happy-path CI | Part-time (tăng 0.75 W8–W10) |
| **DevOps Engineer** | 0.25 | Bizfly + CI/CD + staging/prod, Cloudflare, monitoring cơ bản | Part-time |

**Capacity:** ~32 MD/tuần × 10 tuần ≈ **316 MD** (phù hợp phí $28,440).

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
