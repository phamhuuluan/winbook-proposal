# Roadmap & Cost Model (BRD Ver4)

Roadmap và cost **chỉ** bám Epic / Function / Phase trong BRD Ver4 và `docs/nsc`. Không thêm phase, module hay hạng mục ngoài BRD.

## Tổng mức đầu tư

| Hạng mục | Giá trị | Ghi chú |
| --- | --- | --- |
| **Giai đoạn 1 — MVP** | **~$30,000 USD** | Gồm engineering, QA, PM tối thiểu, deployment, hạ tầng khởi động (10 tuần build) |
| **Tổng roadmap sản phẩm (BRD)** | **~$54,902 · ≈ 1,4 tỷ VND** | MVP + các giai đoạn mở rộng theo BRD — **không** chỉ riêng MVP |
| Quy đổi tham chiếu | 25,500 VND/USD | MVP ~765 triệu VND; còn lại ~635 triệu cho Phase 2+ |

### Gói MVP ~$30,000 — thành phần

| Thành phần | USD | Nguồn |
| --- | --- | --- |
| Engineering (316 MD × $90) | $28,440 | 238 function / 12 module — BRD baseline |
| Deployment, UAT buffer, điều phối | ~$1,560 | Gói mục tiêu MVP (QA/PM/DevOps đã trong team 6.5 FTE) |
| **Tổng gói MVP mục tiêu** | **~$30,000** | Go-live + sử dụng thực tế |

*Hạ tầng cloud 6 tháng đầu (~$9–11K) do Winbook trả vendor — nằm trong ngân sách ≈ 1,4 tỷ VND toàn roadmap, không gói vào $30K engineering.*

## Roadmap theo BRD

| Giai đoạn | Epic | Feature (Function ID) | Nguồn từ BRD | Ước lượng |
| --- | --- | --- | --- | --- |
| Giai đoạn 1 — MVP (10 tuần + Discovery) | EP-00 | Discovery, POC (secure streaming, KNW, Auth), sandbox payment | BRD Epic EP-00 · sheet 3. Full Functions (liên quan POC) | ~$2,160 (24 MD) — trong gói MVP |
|  | EP-M01 | 11 Function — F-ACC-001, F-ACC-002, F-ACC-003, F-ACC-004, F-ACC-005, … (+6) | BRD Module Map M01 · Full Functions (Phase=MVP) | Trong gói MVP ~$30K (phân bổ theo MD Epic) |
|  | EP-M02 | 15 Function — F-KNW-001, F-KNW-002, F-KNW-003, F-KNW-004, F-KNW-005, … (+10) | BRD Module Map M02 · Full Functions (Phase=MVP) | Trong gói MVP ~$30K (phân bổ theo MD Epic) |
|  | EP-M03 | 12 Function — F-CMS-001, F-CMS-002, F-CMS-003, F-CMS-004, F-CMS-005, … (+7) | BRD Module Map M03 · Full Functions (Phase=MVP) | Trong gói MVP ~$30K (phân bổ theo MD Epic) |
|  | EP-M04 | 17 Function — F-ADM-001, F-ADM-002, F-ADM-003, F-ADM-004, F-ADM-005, … (+12) | BRD Module Map M04 · Full Functions (Phase=MVP) | Trong gói MVP ~$30K (phân bổ theo MD Epic) |
|  | EP-M05 | 18 Function — F-CRS-001, F-CRS-002, F-CRS-003, F-CRS-004, F-CRS-005, … (+13) | BRD Module Map M05 · Full Functions (Phase=MVP) | Trong gói MVP ~$30K (phân bổ theo MD Epic) |
|  | EP-M06 | 22 Function — F-ACT-001, F-ACT-002, F-ACT-003, F-ACT-004, F-ACT-005, … (+17) | BRD Module Map M06 · Full Functions (Phase=MVP) | Trong gói MVP ~$30K (phân bổ theo MD Epic) |
|  | EP-M07 | 24 Function — F-VID-001, F-VID-002, F-VID-003, F-VID-004, F-VID-005, … (+19) | BRD Module Map M07 · Full Functions (Phase=MVP) | Trong gói MVP ~$30K (phân bổ theo MD Epic) |
|  | EP-M08 | 24 Function — F-QB-001, F-QB-002, F-QB-003, F-QB-004, F-QB-005, … (+19) | BRD Module Map M08 · Full Functions (Phase=MVP) | Trong gói MVP ~$30K (phân bổ theo MD Epic) |
|  | EP-M09 | 30 Function — F-EXM-001, F-EXM-002, F-EXM-003, F-EXM-004, F-EXM-005, … (+25) | BRD Module Map M09 · Full Functions (Phase=MVP) | Trong gói MVP ~$30K (phân bổ theo MD Epic) |
|  | EP-M10 | 24 Function — F-LRN-001, F-LRN-002, F-LRN-003, F-LRN-004, F-LRN-005, … (+19) | BRD Module Map M10 · Full Functions (Phase=MVP) | Trong gói MVP ~$30K (phân bổ theo MD Epic) |
|  | EP-M11 | 29 Function — F-COM-001, F-COM-002, F-COM-003, F-COM-004, F-COM-005, … (+24) | BRD Module Map M11 · Full Functions (Phase=MVP) | Trong gói MVP ~$30K (phân bổ theo MD Epic) |
|  | EP-M15 | 12 Function — F-SUP-001, F-SUP-002, F-SUP-003, F-SUP-004, F-SUP-005, … (+7) | BRD Module Map M15 · Full Functions (Phase=MVP) | Trong gói MVP ~$30K (phân bổ theo MD Epic) |
|  | EP-CC | Privacy, security baseline, load test, CI/CD | BRD Epic EP-CC | Trong gói MVP |
|  | EP-GL | UAT, staging sign-off, production, hyper-care | BRD Epic EP-GL | Trong gói MVP |
| Giai đoạn 2 — Phase 2 (BRD Module Map) | EP-M12 | 25 Function — F-CRM-001, F-CRM-002, F-CRM-003, F-CRM-004, F-CRM-005, … (+20) | BRD Module Map M12 Phase=Phase 2 | Ước ~$6,750 (75 MD × $90) — re-estimate khi kick-off |
|  | EP-M13 | 30 Function — F-MKT-001, F-MKT-002, F-MKT-003, F-MKT-004, F-MKT-005, … (+25) | BRD Module Map M13 Phase=Phase 2 | Ước ~$8,100 (90 MD × $90) — re-estimate khi kick-off |
|  | EP-M14 | 30 Function — F-AFF-001, F-AFF-002, F-AFF-003, F-AFF-004, F-AFF-005, … (+25) | BRD Module Map M14 Phase=Phase 2 | Ước ~$8,100 (90 MD × $90) — re-estimate khi kick-off |
|  | EP-M16 | 28 Function — F-DOC-001, F-DOC-002, F-DOC-003, F-DOC-004, F-DOC-005, … (+23) | BRD Module Map M16 Phase=Phase 2 | Ước ~$7,560 (84 MD × $90) — re-estimate khi kick-off |
|  | (Backlog) | 106 Function Phase=MVP trên M12–M16 — F-CRM-001, F-CRM-002, F-CRM-003, F-CRM-004, F-CRM-005, … (+101) | BRD Full Functions — Phase=MVP, Module Phase 2 | Gộp estimate Phase 2 khi thương lượng giai đoạn |
|  | EP-M01 | 3 Function — F-ACC-012, F-ACC-013, F-ACC-014 | BRD Full Functions — Phase=Phase 2 | Ước ~$810 (9 MD) |
|  | EP-M04 | 1 Function — F-ADM-018 | BRD Full Functions — Phase=Phase 2 | Ước ~$270 (3 MD) |
|  | EP-M17 | 20 Function — M18-SOC-001, M18-SOC-002, M18-SOC-003, M18-SOC-004, M18-SOC-005, … (+15) | BRD Full Functions — Phase=Phase 2 | Ước ~$5,400 (60 MD) |
| Giai đoạn 3 — Phase 3 (BRD) | EP-M17 | 20 Function — M18-SOC-001, M18-SOC-002, M18-SOC-003, M18-SOC-004, M18-SOC-005, … (+15) | BRD Module Map M17 Phase=Phase 3 | Ước ~$5,400 (60 MD) — backlog |
| Giai đoạn 4 — Future Release (BRD) | EP-M18 | 0 Function — — | BRD Module Map M18 Phase=Future | Ước ~$0 (0 MD) — backlog |
|  | EP-M19 | 0 Function — — | BRD Module Map M19 Phase=Future | Ước ~$0 (0 MD) — backlog |
|  | EP-M20 | 0 Function — — | BRD Module Map M20 Phase=Future | Ước ~$0 (0 MD) — backlog |
|  | (Future functions) | 6 Function — F-CRM-023, F-MKT-025, F-MKT-026, F-MKT-027, F-MKT-028, … (+1) | BRD Full Functions — Phase=Future | Backlog — theo BRD M18–M20 |
