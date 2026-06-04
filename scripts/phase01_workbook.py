#!/usr/bin/env python3
"""Generate docs/phase-01/PHASE1_DISCOVERY_WINBOOK.xlsx from repo constants (Phase 1)."""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "phase-01" / "PHASE1_DISCOVERY_WINBOOK.xlsx"

HEADER_FILL = PatternFill("solid", fgColor="4472C4")
HEADER_FONT = Font(color="FFFFFF", bold=True)
WRAP = Alignment(wrap_text=True, vertical="top")


def style_header(ws, row: int = 1, ncol: int | None = None):
    ncol = ncol or ws.max_column
    for c in range(1, ncol + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def autofit_min(ws, widths: dict[int, float]):
    for col, w in widths.items():
        ws.column_dimensions[get_column_letter(col)].width = w


def main():
    wb = Workbook()
    # --- 00_Meta ---
    ws0 = wb.active
    ws0.title = "00_Meta"
    meta = [
        ("Tài liệu", "Phase 1 — Discovery WinEdu (WINBOOK)"),
        ("Workbook", "PHASE1_DISCOVERY_WINBOOK.xlsx"),
        ("Phiên bản", "v0.1"),
        ("Status", "Draft"),
        ("Ngày", "2026-05-20"),
        ("PO WinEdu", "TBD — họ tên + email (owner: Ban GĐ / PO)"),
        ("Nguồn REQ", "Xác định tính năng.md §A–E"),
        ("Stub Markdown", "DISCOVERY_RESPONSES.md, DATA_INVENTORY.md, PRODUCT_CATALOG.md"),
    ]
    for i, (k, v) in enumerate(meta, start=1):
        ws0.cell(row=i, column=1, value=k).font = Font(bold=True)
        ws0.cell(row=i, column=2, value=v).alignment = WRAP
    ws0.column_dimensions["A"].width = 22
    ws0.column_dimensions["B"].width = 72

    def add_sheet(name: str):
        ws = wb.create_sheet(name)
        return ws

    # --- A_Confirm ---
    ws = add_sheet("A_Confirm")
    ws.append(["Mục", "Trích master", "Xác nhận WinEdu"])
    rows_a = [
        (
            "A.1 Tuyên bố vấn đề",
            "§A.1 — Nền tảng web tập trung: sách in → mã cào → khóa video → ngân hàng CH → thi thử → lỗ hổng → gợi ý ôn → mua thêm; TMĐT + Sapo; THPT 10–12 + phụ huynh; mở rộng live/MXH/AI/LMS (Ver 2).",
            "TBD — WinEdu: Đồng ý / Sửa (owner: PO WinEdu)",
        ),
        (
            "A.2 Mô hình 4 kênh × PDCA",
            "§A.2 — 4 kênh: Bán SP/DV (TMĐT+Affiliate), Thu phí gói, Data service (CRM analytics), B2B2C LMS/GV; PDCA.",
            "TBD — WinEdu: Đồng ý / Sửa (owner: PO WinEdu)",
        ),
        (
            "A.3 Actor & giá trị Ver1/Ver2",
            "§A.3 — HS / PH / GV-Admin / Admin KD / Hệ thống ngoài.",
            "TBD — WinEdu: Đồng ý / Sửa (owner: PO WinEdu)",
        ),
        (
            "A.4 Golden flows G1–G3",
            "§A.4 — G1 Học, G2 Thi, G3 Mua + mã cào.",
            "TBD — WinEdu: Đồng ý / Sửa (owner: PO WinEdu)",
        ),
        (
            "A.5 Ràng buộc KTNV (1–5)",
            "§A.5 — Cây KT; câu↔video tag/link; SP web=Sapo hậu cần; mã cào entitlement; 3 thiết bị/TK + SEC-02.",
            "TBD — WinEdu: Đồng ý / Sửa (owner: PO WinEdu)",
        ),
    ]
    for r in rows_a:
        ws.append(r)
    style_header(ws)
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.alignment = WRAP
    autofit_min(ws, {1: 28, 2: 62, 3: 42})
    ws.freeze_panes = "A2"

    # --- B_Baseline ---
    ws = add_sheet("B_Baseline")
    ws.append(["ID", "Baseline master", "Xác nhận / giá trị thực tế", "Ghi chú"])
    rows_b = [
        ("SCALE-01", "CCU cao điểm 10.000 (~80% video/thi); off-peak 3.000–5.000", "TBD", "master §B"),
        ("SCALE-02", "Burst ×5", "TBD", "event / mùa thi"),
        ("SCALE-03", "MAU năm 1: 10.000 + +5.000/tháng", "TBD", ""),
        ("SCALE-04", "MAU tầm nhìn 50.000", "TBD", "capacity roadmap Phase 4"),
        ("SCALE-05", "Đăng ký: ~20.000 + +20.000/tháng (2 năm đầu)", "TBD", ""),
        ("MEDIA-01", "Video 1080p max", "TBD", ""),
        ("DATA-01", "Storage 1 TB ban đầu; ceiling 5 TB", "TBD", "1TB sprint / 5TB architecture"),
        ("SEC-01", "Max 3 thiết bị đăng nhập / TK", "TBD", "ACCT-002"),
    ]
    for r in rows_b:
        ws.append(r)
    style_header(ws)
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.alignment = WRAP
    autofit_min(ws, {1: 12, 2: 48, 3: 28, 4: 36})
    ws.freeze_panes = "A2"

    # --- C_R1 ---
    ws = add_sheet("C_R1")
    ws.append(["Module R1", "In / Out (theo master §C.1)", "Ghi chú WinEdu"])
    rows_c1 = [
        (
            "ACCT",
            "In: ĐK/email, MXH (Should), profile, quên MK, mã cào, 3 thiết bị, tag user cơ bản. Out R1: Nạp ví (Could).",
            "TBD — Đồng ý / CR",
        ),
        (
            "COURSE",
            "In: Thư viện video, mục lục, xem+tiến độ, comment, chống tải, chứng chỉ, xem thử. Out: SCORM, lộ trình popup ôn, timeline.",
            "TBD",
        ),
        (
            "EXAM",
            "In: Import Word/MathType, ma trận đề, làm/chấm, lời giải, tra cứu ID. Out: Credit, đánh giá năng lực full, PDF trả phí.",
            "TBD",
        ),
        (
            "SALE",
            "In: SP, giỏ, COD/CK, KM cơ bản, Sapo sync, blog, popup đơn giản. Out: ZNS automation, loyalty, funnel full FigJam.",
            "TBD",
        ),
        (
            "LINK",
            "In: Gợi ý chủ đề sau thi (rule/tag). Out: AI, hồ sơ 30 ngày, credit.",
            "TBD",
        ),
    ]
    for r in rows_c1:
        ws.append(r)
    style_header(ws)
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.alignment = WRAP
    autofit_min(ws, {1: 12, 2: 72, 3: 28})
    ws.freeze_panes = "A2"

    # --- C_R2 ---
    ws = add_sheet("C_R2")
    ws.append(["R2 (V2.1 / V2.2)", "Ghi chú"])
    ws.append(["V2.1", "Livestream (bắt buộc), CRM nâng cao, Thư viện tài liệu — master §C.2"])
    ws.append(["V2.2", "MXH, AI cá nhân hóa, Phụ huynh, LMS/GV — master §C.2"])
    ws.append(["TBD", "WinEdu: ngày mục tiêu release — WINEDU_PLATFORM_FIRST_VER1_VER2.md §2"])
    style_header(ws)
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.alignment = WRAP
    autofit_min(ws, {1: 14, 2: 72})

    # --- Never_v1 ---
    ws = add_sheet("Never_v1")
    ws.append(["Never v1 (không vào R1)", "Ghi chú"])
    ws.append(
        [
            "Livestream, MXH, CRM nâng cao, thư viện tài liệu độc lập, AI, phụ huynh portal, LMS/GV marketplace, kỳ thi BXH",
            "theo master §C.1",
        ]
    )
    ws.append(["TBD", "WinEdu bổ sung Never nội bộ + CR nếu khác master"])
    style_header(ws)
    autofit_min(ws, {1: 80, 2: 36})

    # --- D_Gate ---
    ws = add_sheet("D_Gate")
    ws.append(["Hạng mục", "Trạng thái", "Ghi chú"])
    ws.append(["Bộ trả lời Phase 1 (100% ô)", "Draft", "D-G01–G07: TBD có owner"])
    ws.append(["Scope ký SCOPE_VER1_VER2_PLATFORM.md", "TBD", "WINEDU_PLATFORM_FIRST_VER1_VER2.md §9"])
    ws.append(["Discovery Report §E.3", "Phase 2", "skeleton master"])
    style_header(ws)
    autofit_min(ws, {1: 42, 2: 18, 3: 48})

    # --- E_Gap ---
    ws = add_sheet("E_Gap")
    ws.append(["ID", "Nội dung (§E.2 master)", "Trả lời đầy đủ", "Owner", "Deadline validate"])
    rows_e = [
        ("D-G01", "Doanh thu 6/12/24 tháng (tỷ VND + giả định)", "TBD", "PO WinEdu", "TBD"),
        ("D-G02", "Retention / LTV (% 30/90 ngày, LTV ước)", "TBD", "Marketing WinEdu", "TBD"),
        ("D-G03", "Đối thủ top 3 (tên + điểm mạnh/yếu)", "TBD", "PO WinEdu", "TBD"),
        ("D-G04", "Ngân sách dự án (CapEx/OpEx)", "TBD", "CFO / PO WinEdu", "TBD"),
        ("D-G05", "PO + người ký CR (họ tên, email)", "TBD", "Ban GĐ WinEdu", "TBD"),
        ("D-G06", "Hiện trạng web + Sapo (URL, phiên bản, tích hợp)", "TBD", "IT WinEdu", "TBD"),
        ("D-G07", "Sponsor/PO xác nhận đã đọc D0 (họ tên + ngày)", "TBD", "Sponsor / PO WinEdu", "TBD"),
    ]
    for r in rows_e:
        ws.append(r)
    style_header(ws)
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.alignment = WRAP
    autofit_min(ws, {1: 10, 2: 52, 3: 28, 4: 22, 5: 18})
    ws.freeze_panes = "A2"

    # --- E1_Checklist ---
    ws = add_sheet("E1_Checklist")
    ws.append(["Mục", "WinEdu xác nhận §E.1 (tick trong ô)", "Ghi chú"])
    ws.append(
        [
            "E.1 — Đã đọc §E.1 master (PDCA, scope Ver1/2, quy mô, funnel FigJam, rủi ro)",
            "",
            "TBD — Owner PO WinEdu",
        ]
    )
    style_header(ws)
    autofit_min(ws, {1: 52, 2: 36, 3: 36})

    # --- References ---
    ws = add_sheet("References")
    ws.append(["Nguồn", "Ngày / link", "Ghi chú"])
    ws.append(["Master REQ", "Xác định tính năng.md", "§A–E baseline + §C scope"])
    ws.append(["Platform-First", "WINEDU_PLATFORM_FIRST_VER1_VER2.md", "Release train"])
    ws.append(
        [
            "FigJam TMĐT",
            "https://www.figma.com/board/sRakUAtB4w8KYrvieKiAv2/Web-WinEdu?node-id=0-1",
            "Funnel — xác nhận quyền xem",
        ]
    )
    style_header(ws)
    autofit_min(ws, {1: 18, 2: 56, 3: 40})

    # --- Data_Inventory ---
    ws = add_sheet("Data_Inventory")
    ws.append(["Loại dữ liệu", "Có? (Y/N)", "Vị trí / link / tên file", "Ghi chú (format, phiên bản)"])
    rows_di = [
        ("Web hiện tại (nếu có)", "[WinEdu điền]", "[WinEdu điền]", "URL + CMS / stack"),
        ("Sapo (store, plan, admin)", "[WinEdu điền]", "[WinEdu điền]", "plan; sync đơn/SP"),
        ("Video mẫu 1080p", "[WinEdu điền]", "[WinEdu điền]", "drive/path; codec"),
        ("Word + MathType mẫu (EXAM)", "[WinEdu điền]", "[WinEdu điền]", ".docx + version"),
        ("Export SP / đơn / mã cào", "[WinEdu điền]", "[WinEdu điền]", "CSV/Excel; SKU"),
        ("FigJam / funnel TMĐT", "[WinEdu điền]", "[WinEdu điền]", "link + quyền"),
        ("Khác (CDN, email, …)", "[WinEdu điền]", "[WinEdu điền]", "ESP; OTP domain"),
        ("Mẫu mã cào (in/export kho)", "[WinEdu điền]", "[WinEdu điền]", "format; SP↔khóa"),
        ("Chứng chỉ / brand in ấn", "[WinEdu điền]", "[WinEdu điền]", "optional Phase 3"),
        ("Cây kiến thức (sheet hiện có)", "[WinEdu điền]", "[WinEdu điền]", "critical R1"),
    ]
    for r in rows_di:
        ws.append(r)
    style_header(ws)
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.alignment = WRAP
    autofit_min(ws, {1: 36, 2: 18, 3: 36, 4: 44})
    ws.freeze_panes = "A2"

    # --- Product_Catalog ---
    ws = add_sheet("Product_Catalog")
    ws.append(
        [
            "ID SP",
            "Tên",
            "Loại (sách/khóa/gói/combo)",
            "Giá tham chiếu (VND)",
            "Kênh bán (web/Sapo/đại lý)",
            "Liên kết mã cào / video / thi",
            "Ghi chú",
        ]
    )
    rows_pc = [
        (
            "PILOT-001",
            "Sách ôn tập Toán 12 — Tập 1 (tên mẫu)",
            "Sách in",
            "[WinEdu điền]",
            "[WinEdu điền]",
            "MC-PILOT-001 in kèm",
            "kênh sách + mã",
        ),
        (
            "PILOT-002",
            "Khóa video Toán 12 — Chương Ứng dụng đạo hàm (mẫu)",
            "Khóa",
            "[WinEdu điền]",
            "[WinEdu điền]",
            "mã combo PILOT-001 hoặc MC-PILOT-002",
            "G1 COURSE",
        ),
        (
            "PILOT-003",
            "Combo: Sách Tập 1 + Khóa cùng chương",
            "Combo",
            "[WinEdu điền]",
            "[WinEdu điền]",
            "1 mã cào unlock (rule: WinEdu điền)",
            "G3 mua + mã",
        ),
        (
            "PILOT-004",
            "Gói / lượt thi thử Toán 12 — Đề minh họa 01",
            "Gói / lượt thi",
            "[WinEdu điền]",
            "[WinEdu điền]",
            "EXAM + có thể bundle PILOT-002",
            "G2 Thi — cần Word mẫu",
        ),
    ]
    for r in rows_pc:
        ws.append(r)
    style_header(ws)
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.alignment = WRAP
    autofit_min(ws, {1: 12, 2: 38, 3: 22, 4: 22, 5: 28, 6: 36, 7: 28})
    ws.freeze_panes = "A2"

    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
