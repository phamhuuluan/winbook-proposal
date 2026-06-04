#!/usr/bin/env python3
"""Build single-file non-tech explainer HTML from docs/nsc/*.md."""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from nsc_ia_ui import (
    BUSINESS_GROUPS,
    IA_JS,
    IA_LAYOUT_CSS,
    N_EPICS,
    N_FEATURES_TOTAL,
    build_bottom_nav,
    build_business_group_view,
    build_executive_body,
    build_feature_browser,
    build_ia_sidebar,
    build_modules_grid,
    build_sidebar_header,
    mod_slug,
    parse_features_data,
    wrap_view,
)

from brd_cost_roadmap import (
    MVP_TARGET_USD,
    ROADMAP_TOTAL_VND,
    build_roadmap_html_table,
    cost_allocation,
    generate_outputs,
)
from video_delivery_mvp import (
    INFRA_MVP_MONTHLY_HIGH,
    INFRA_MVP_MONTHLY_LOW,
    build_video_delivery_html_section,
    flow_cloud_mvp_html,
    write_report,
)
from nsc_table_utils import (
    DAYS_PER_MONTH,
    ENG_FEE_USD,
    ENG_MD_TOTAL,
    ENG_RATE_USD,
    MVP_FN_COMMITTED,
    MVP_FX_VND,
    MVP_TARGET_USD,
    ROADMAP_TOTAL_USD,
    ROADMAP_TOTAL_VND,
    ROADMAP_TOTAL_VND_IMPL,
    ROLE_DAILY_RATES_USD,
    WEEKS_DEV,
    WEEKS_DISCOVERY,
    fmt_vnd_ty,
    roadmap_cost_usd_vnd,
    normalize_all_tables_in_blocks,
    normalize_table_rows,
)

VENDOR_LABEL = "Vendor"
TEAM_LABEL = "Development Team"
TOTAL_WEEKS = WEEKS_DISCOVERY + WEEKS_DEV + 2  # + UAT/hardening
INFRA_MONTHLY_LOW = INFRA_MVP_MONTHLY_LOW
INFRA_MONTHLY_HIGH = INFRA_MVP_MONTHLY_HIGH
INFRA_MONTHS = 6
ROADMAP_TOTAL_VND_LABEL = roadmap_cost_usd_vnd()
MVP_DEPLOY_BUFFER_USD = MVP_TARGET_USD - ENG_FEE_USD
_ROADMAP_CACHE: dict | None = None


def _roadmap_data() -> dict:
    global _ROADMAP_CACHE
    if _ROADMAP_CACHE is None:
        _ROADMAP_CACHE = generate_outputs()
    return _ROADMAP_CACHE


ROOT = Path(__file__).resolve().parents[1]
NSC_DIR = ROOT / "docs" / "nsc"
OUT = NSC_DIR / "nsc-winbook-he-thong-giai-thich.html"

README_SKIP_H2 = frozenset({"nguồn", "ghi-chú-chuyển-đổi", "nội-dung-proposal", "mục-lục"})

FILES_ORDER = [
    ("00-proposal-cover.md", "cover", "📄", "Trang bìa đề xuất"),
    ("01-overview.md", "overview", "🎯", "Tổng quan & phương pháp"),
    ("02-epics.md", "epics", "🧩", "Danh mục Epic (gói công việc lớn)"),
    ("03-team-structure.md", "team", "👥", "Cơ cấu nhân sự"),
    ("04-features.md", "features", "✨", "Danh sách tính năng (380)"),
    ("05-assumptions.md", "assumptions", "📌", "Giả định & ràng buộc"),
    ("06-sprint-timeline.md", "timeline", "📅", f"Lịch MVP {WEEKS_DEV} tuần dev"),
    ("07-proposed-cost.md", "cost", "📎", "Phụ lục — diễn giải chi phí"),
    ("08-phase-0.md", "phase0", "🔬", "Phase 0 — Discovery & POC"),
    ("09-phase-1.md", "phase1", "🏗️", "Phase 1 — Xây dựng & Go-live"),
    ("10-risks-mitigation.md", "risks", "⚠️", "Rủi ro & giảm thiểu"),
    ("11-case-study.md", "casestudy", "📚", "Case study"),
    ("12-roadmap-cost-model.md", "roadmap", "🗓️", "Roadmap & Cost Model (BRD)"),
]

FILE_PURPOSE = {
    "cover": "Trang bìa proposal — layout trình bày, không có bảng số liệu.",
    "overview": "Mục tiêu MVP, phạm vi 12 module, stack công nghệ và kiến trúc.",
    "epics": "23 Epic — EP-00 Discovery, EP-M01…EP-M20, EP-CC, EP-GL.",
    "team": "Cơ cấu tinh gọn 6.5 FTE — vai trò, trách nhiệm, đa nhiệm.",
    "features": "380 tính năng — Function ID, acceptance criteria và business rule.",
    "assumptions": "Các giả định phải đúng để dự án thành công: phạm vi, nội dung, hạ tầng, tích hợp, tuân thủ.",
    "timeline": f"Ma trận tuần × Epic — roadmap {WEEKS_DEV} tuần development song song.",
    "cost": "Giải thích ngữ cảnh từng mục chi phí — mọi con số nằm ở «Bảng giá đầy đủ» phía trên.",
    "phase0": f"Discovery & POC — {WEEKS_DISCOVERY} tuần: baseline BRD, 3 POC, sandbox payment.",
    "phase1": f"Build MVP — {WEEKS_DEV} tuần, 5 sprint, work package theo module.",
    "risks": "Rủi ro chính với khả năng × tác động và phương án giảm thiểu.",
    "casestudy": "Tham chiếu triển khai tương tự (ẩn danh) — EdTech, payment, secure streaming.",
    "roadmap": "Lộ trình sản phẩm và cost model — chỉ từ Epic/Function/Phase BRD Ver4.",
}

EPIC_PLAIN = {
    "EP-01": ("Khởi động & thử nghiệm", "Ban lãnh đạo Winbook, PM, đội kỹ thuật", "Tuần 1–2 (Sprint 0)"),
    "EP-02": ("Tài khoản & đăng nhập", "Học sinh, phụ huynh, admin", "Sprint 1–2"),
    "EP-03": ("Cây kiến thức", "Admin nội dung, học sinh (bản đồ năng lực)", "Sprint 1–3"),
    "EP-04": ("Khóa học & mã cào", "Admin, học sinh, kinh doanh", "Sprint 2–3"),
    "EP-05": ("Video & kiểm soát truy cập", "Học sinh xem bài", "Sprint 3–5"),
    "EP-06": ("Ngân hàng đề & thi thử", "Học sinh, giáo viên biên soạn", "Sprint 3–5"),
    "EP-07": ("Gợi ý học (rule-based)", "Học sinh, marketing", "Sprint 4–5"),
    "EP-08": ("Mua hàng & thanh toán", "Học sinh, phụ huynh, kế toán", "Sprint 4–6"),
    "EP-09": ("Marketing & CRM", "Marketing, sales, KOL", "Sprint 5–6"),
    "EP-10": ("Hỗ trợ & báo cáo phụ huynh", "CSKH, phụ huynh", "Sprint 5–6"),
    "EP-11": ("Admin & báo cáo CEO", "CEO, admin, vận hành", "Sprint 5–6"),
    "EP-12": ("Bảo mật, pháp lý, tải cao", "Toàn hệ thống", "Sprint 0, 5–7"),
    "EP-13": ("Ra mắt & hyper-care", "Toàn bộ stakeholder", "Sprint 8 + buffer"),
}

GLOSSARY = [
    ("MVP", "Phiên bản đầu tiên đủ để bán và vận hành — web học tập + mua hàng, chưa gồm app riêng hay AI chatbot."),
    ("Module", "Một khối chức năng lớn của hệ thống (vd. đăng nhập, video, thanh toán)."),
    ("CCU", "Số người đang dùng hệ thống cùng lúc. Càng nhiều CCU thì cần thêm máy chủ — nhưng có thể bắt đầu nhỏ và mở rộng dần."),
    ("Scale up / scale down", "Tăng hoặc giảm cấu hình máy chủ theo lượng truy cập — trả đúng mức đang dùng."),
    (
        "Kiểm soát truy cập video (MVP)",
        "Đăng nhập, kiểm tra quyền khóa, link phát có thời hạn, watermark — hạn chế tải/chia sẻ trái phép, không chống copy tuyệt đối.",
    ),
    ("Mã cào / mã kích hoạt", "Mã in kèm sách — nhập vào web để mở khóa học hoặc quyền xem."),
    ("Credit", "Điểm nội bộ trong tài khoản — dùng để tạo đề luyện hoặc mở thêm nội dung."),
    ("Cây kiến thức", "Sơ đồ môn → chương → bài — mọi video, câu hỏi, gợi ý ôn đều gắn vào đây."),
    ("Bizfly Cloud", "Nền tảng cloud Việt Nam: máy chủ ứng dụng, cơ sở dữ liệu, có thể mở rộng từng bước."),
    (
        "Object Storage (video)",
        "Kho lưu file video trên cloud; chỉ phát sau khi API xác nhận quyền — không để link tải công khai cố định.",
    ),
    ("Cloudflare", "Lớp bảo vệ website trước tấn công, giúp truy cập ổn định hơn."),
    ("UAT", "Giai đoạn Winbook và người dùng thử hệ thống thật trước khi mở rộng công khai."),
    ("POC", "Thử nghiệm nhỏ (vd. xem video trên iPhone, thanh toán thử) trước khi làm hàng loạt."),
]

# (mid, title, plain, purpose, benefits, users, risks, example, flow_title, flow_steps)
_MODULES_RAW = [
    (
        "M01 ACC",
        "Tài khoản & đăng nhập",
        "Cổng vào hệ thống — biết ai đang học, ai đang quản trị.",
        "Tạo tài khoản, đăng nhập, phân quyền học sinh / phụ huynh / admin, giới hạn thiết bị.",
        "Học sinh đăng ký nhanh; phụ huynh liên kết theo dõi con; admin kiểm soát ai được làm gì.",
        "Học sinh, phụ huynh, admin, CSKH.",
        "Không có module này thì không phân biệt được người dùng, không bảo vệ khóa trả phí, không audit được.",
        "Học sinh đăng ký bằng SĐT → đăng nhập Google → vào khóa Toán 12.",
        "Luồng đăng nhập",
        [
            ("Người dùng", "Mở web Winbook, nhập tài khoản hoặc Google."),
            ("Hệ thống", "Kiểm tra mật khẩu, tạo phiên làm việc an toàn."),
            ("Kết quả", "Vào đúng khu vực học sinh hoặc admin."),
        ],
    ),
    (
        "M02 KNW",
        "Cây kiến thức",
        "Bản đồ môn học — mọi nội dung gắn đúng chỗ.",
        "Chuẩn hóa cấu trúc môn → chương → bài để gắn video, câu hỏi, báo cáo điểm yếu.",
        "Học sinh tìm bài đúng chuyên đề; biên tập quản lý nội dung có hệ thống; gợi ý ôn theo lỗ hổng.",
        "Admin nội dung, học sinh (xem bản đồ), hệ thống gợi ý.",
        "Thiếu cây kiến thức thì video/câu hỏi rời rạc, không báo cáo được điểm yếu theo môn.",
        "Gắn video «Đạo hàm» vào node Toán 12 → Chương 2 → Bài 3.",
        "Dữ liệu gắn vào cây",
        [
            ("Biên tập", "Tạo/sửa node trên cây."),
            ("Hệ thống", "Lưu mã node ổn định."),
            ("Nội dung", "Video, câu hỏi, đề thi trỏ vào node."),
        ],
    ),
    (
        "M03 CMS",
        "Quy trình nội dung",
        "Kiểm soát bài giảng trước khi học sinh thấy.",
        "Soạn → duyệt → xuất bản; tránh đăng nhầm bài chưa kiểm tra.",
        "Chất lượng nội dung đồng nhất; có lịch sử ai sửa gì.",
        "Biên tập, người duyệt, admin.",
        "Không có quy trình thì dễ lộ đáp án sai hoặc bài nháp lên web.",
        "Giáo viên soạn bài → trưởng nhóm duyệt → học sinh mới thấy.",
        "Luồng xuất bản",
        [
            ("Draft", "Soạn nội dung."),
            ("Review", "Người duyệt kiểm tra."),
            ("Published", "Học sinh mới xem được."),
        ],
    ),
    (
        "M04 ADM",
        "Admin & báo cáo",
        "Trung tâm điều hành cho CEO và vận hành.",
        "Dashboard doanh thu, học tập, đơn hàng; cấu hình hệ thống.",
        "Ra quyết định nhanh: khóa nào bán chạy, học sinh bỏ học ở đâu.",
        "CEO, admin, vận hành.",
        "Không có báo cáo tập trung thì phải xuất Excel thủ công, chậm và sai lệch.",
        "CEO xem doanh thu tuần + % học sinh hoàn thành khóa.",
        "Dữ liệu về admin",
        [
            ("Các module", "Gửi log học tập, đơn hàng, tiến độ."),
            ("ADM", "Tổng hợp thành biểu đồ/bảng."),
            ("Người quản lý", "Xem và hành động."),
        ],
    ),
    (
        "M05 CRS",
        "Khóa học",
        "Gói sản phẩm học — chương, bài, quyền truy cập.",
        "Tạo catalog khóa, cấu trúc chương/bài, ghi nhận ai được học.",
        "Học sinh thấy lộ trình rõ; kinh doanh bán đúng gói.",
        "Học sinh, admin khóa học, sale.",
        "Không có khóa học thì video/đề không gom thành sản phẩm bán được.",
        "Khóa «Luyện thi THPT 2026» gồm 40 bài video + 10 đề luyện.",
        "Mua → được học",
        [
            ("Khách", "Mua khóa hoặc nhập mã cào."),
            ("Hệ thống", "Ghi quyền enrollment."),
            ("Học sinh", "Mở từng bài trong khóa."),
        ],
    ),
    (
        "M06 ACT",
        "Mã cào / kích hoạt",
        "Cầu nối sách giấy và học online.",
        "Tạo lô mã, quét/nhập mã để mở khóa/tài liệu/credit.",
        "Bán kèm sách in; chống dùng chung mã trái phép.",
        "Học sinh, admin vận hành, CSKH.",
        "Không có mã cào thì phải kích hoạt thủ công — tốn nhân sự, dễ lỗi.",
        "Mã trong sách Toán 12 → nhập web → mở 3 tháng khóa online.",
        "Kích hoạt mã",
        [
            ("Học sinh", "Nhập mã trên web."),
            ("Hệ thống", "Kiểm tra mã còn hạn, chưa dùng."),
            ("Entitlement", "Mở đúng khóa/tài liệu đã cấu hình."),
        ],
    ),
    (
        "M07 VID",
        "Video bài giảng",
        "Xem bài giảng trên web với kiểm soát truy cập phù hợp MVP.",
        "Phát video mượt; kiểm soát ai được xem; lưu tiến độ xem.",
        "Học sinh học liên tục trên điện thoại/máy tính; Winbook hạn chế xem/tải trái phép nội dung trả phí.",
        "Học sinh (xem), hệ thống (lưu % hoàn thành).",
        "Video tải trực tiếp MP4 → dễ chia sẻ lậu, mất doanh thu.",
        "Học 15 phút → tắt máy → lần sau mở tiếp đúng chỗ dừng.",
        "Xem video",
        [
            ("Học sinh", "Bấm play trên web."),
            ("Winbook API", "Kiểm tra quyền, cấp link phát có thời hạn."),
            ("Storage + CDN", "Phát segment video; watermark trên player."),
            ("Database", "Lưu % xem để báo cáo."),
        ],
    ),
    (
        "M08 QB",
        "Ngân hàng câu hỏi",
        "Kho đề — nguồn cho bài thi và sách.",
        "Lưu trữ câu hỏi, đáp án, lời giải; import từ Word; gắn node kiến thức.",
        "Tạo đề nhanh; tra mã câu in trên sách; thống nhất chất lượng đề.",
        "Biên tập, giáo viên, hệ thống thi.",
        "Không có kho câu hỏi thì mỗi đề phải nhập tay, không scale được 20K câu.",
        "Import 500 câu Toán → gắn node → dùng cho đề luyện tuần.",
        "Câu hỏi → đề thi",
        [
            ("Biên tập", "Thêm/sửa câu trong kho."),
            ("Exam", "Bốc câu theo ma trận."),
            ("Học sinh", "Làm bài, nhận điểm."),
        ],
    ),
    (
        "M09 EXM",
        "Thi & luyện tập",
        "Trải nghiệm làm bài và chấm điểm.",
        "Ma trận đề, làm bài online, chấm tự động, báo cáo theo node.",
        "Học sinh luyện đúng format thi thật; giáo viên giảm chấm tay.",
        "Học sinh, giáo viên, admin học thuật.",
        "Không có engine thi thì chỉ xem video, khó đo năng lực.",
        "Làm 40 câu trắc nghiệm 90 phút → xem điểm + điểm yếu Hình học.",
        "Làm bài thi",
        [
            ("Học sinh", "Bắt đầu attempt."),
            ("Hệ thống", "Khóa bộ câu, đếm giờ, chấm."),
            ("Báo cáo", "Điểm + gợi ý ôn (M10)."),
        ],
    ),
    (
        "M10 LRN",
        "Gợi ý ôn luyện",
        "Trợ lý học tập theo quy tắc (chưa AI chat).",
        "Phân tích điểm yếu → gợi ý video/đề phù hợp.",
        "Học sinh biết ôn gì tiếp; tăng tỷ lệ hoàn thành khóa.",
        "Học sinh.",
        "Không có gợi ý thì học sinh mù hướng sau khi làm bài kém.",
        "Yếu «Hàm số» → hệ thống gợi ý 2 video + 1 đề luyện.",
        "Từ điểm yếu → hành động",
        [
            ("EXM/QB", "Cung cấp điểm theo node."),
            ("LRN", "Chọn nội dung gợi ý."),
            ("Học sinh", "Bấm vào học tiếp."),
        ],
    ),
    (
        "M11 COM",
        "Mua hàng & thanh toán",
        "Cửa hàng online — doanh thu số.",
        "Giỏ hàng, VNPay/VietQR, đơn hàng, tự mở quyền sau thanh toán.",
        "Phụ huynh mua khóa trong vài phút; giảm thao tác CSKH kích hoạt tay.",
        "Học sinh, phụ huynh, kế toán, sale.",
        "Không có thanh toán tích hợp → chuyển khoản thủ công, chậm, sai sót.",
        "Chọn khóa 990K → VietQR → thanh toán → tự vào học ngay.",
        "Thanh toán → mở khóa",
        [
            ("Khách", "Thanh toán trên cổng."),
            ("Cổng", "Báo «thành công» về Winbook."),
            ("Hệ thống", "Mở khóa/credit, gửi email."),
        ],
    ),
    (
        "M15 SUP",
        "Hỗ trợ khách hàng",
        "Kênh liên hệ khi gặp sự cố.",
        "Form/chat hỗ trợ, ticket cơ bản cho CSKH.",
        "Giảm bức xúc; lưu lịch sử hỗ trợ.",
        "Học sinh, phụ huynh, CSKH.",
        "Không có kênh hỗ trợ → mất niềm tin khi lỗi thanh toán/video.",
        "Không vào được khóa sau thanh toán → gửi form → CSKH tra đơn.",
        "Hỗ trợ",
        [
            ("User", "Gửi yêu cầu."),
            ("CSKH", "Xem đơn/tài khoản liên quan."),
            ("Giải quyết", "Cập nhật quyền hoặc hướng dẫn."),
        ],
    ),
]

INFRA_STAGES = [
    (
        "Giai đoạn khởi động",
        "1.000 – 5.000 CCU",
        "Hạ tầng tối thiểu, chi phí thấp",
        "1–2 máy chủ ứng dụng, 1 database vừa đủ, CDN video theo lưu lượng thực tế. "
        "Phù hợp ra mắt, pilot, soft launch.",
        f"Ước ~${INFRA_MONTHLY_LOW:,}–{INFRA_MONTHLY_HIGH:,}/tháng (Bizfly + video storage/CDN + Cloudflare + email) — trả theo mức dùng.",
    ),
    (
        "Giai đoạn tăng trưởng",
        "5.000 – 10.000 CCU",
        "Tăng tài nguyên có kiểm soát",
        "Thêm CPU/RAM app, nâng cấp database, bật cache/queue khi cần. "
        "Theo dõi metric trước khi scale.",
        "Chi phí tăng từng bước — không nhảy vọt nếu chưa cần.",
    ),
    (
        "Giai đoạn cao điểm",
        "10.000 – 20.000 CCU",
        "Chuẩn bị đợt thi / campaign",
        "Nhiều instance app (scale-out), DB read replica hoặc gói lớn hơn, "
        "tối ưu CDN video. Có kế hoạch load test trước sự kiện.",
        "Đầu tư thêm trước mùa thi; có thể giảm lại sau mùa.",
    ),
    (
        "Giai đoạn quy mô lớn",
        "20.000+ CCU",
        "Theo nhu cầu kinh doanh",
        "Mở rộng từng thành phần (app, DB, queue, monitoring). "
        "Chỉ thêm công nghệ phức tạp khi số liệu chứng minh cần thiết.",
        "Chi phí gắn với tăng trưởng thực — không cam kết mức cố định từ ngày đầu.",
    ),
]

DECISION_FAQ = [
    (
        "Ban đầu cần đầu tư hạ tầng bao nhiêu?",
        f"Giai đoạn ra mắt thường khoảng ${INFRA_MONTHLY_LOW:,}–{INFRA_MONTHLY_HIGH:,} USD/tháng "
        f"(cloud Việt Nam + video + bảo vệ web), trả theo mức dùng thực tế. "
        f"Gói MVP mục tiêu ~${MVP_TARGET_USD:,} (engineering ${ENG_FEE_USD:,} — mục Bảng giá).",
    ),
    (
        "Chi phí hạ tầng tăng khi nào?",
        "Khi số người online đồng thời tăng ổn định, dung lượng video phát nhiều hơn, "
        "hoặc trước đợt thi/campaign cần dự phòng. Mỗi lần scale có thể thương lượng cấu hình cụ thể.",
    ),
    (
        "Khi nào cần mở rộng hạ tầng?",
        "Khi website chậm, máy chủ thường quá tải, hoặc dự kiến nhiều người vào cùng lúc (vd. đợt thi). "
        "Nên chuẩn bị trước 1–2 tuần.",
    ),
    (
        "Nếu lượng người dùng thấp hơn dự kiến?",
        "Có thể giảm cấu hình máy chủ (scale down), tối ưu chi phí video theo lượt xem thực tế. "
        "Không bắt buộc giữ máy chủ lớn khi ít người dùng.",
    ),
    (
        "Nếu lượng người dùng tăng đột biến?",
        "Cloudflare lọc traffic bất thường; app scale thêm instance; queue xử lý nền (chấm bài, email). "
        "Kế hoạch MVP gồm load test trước go-live; đợt siêu peak có thể tạm tăng cấu hình hoặc giới hạn đăng ký thi theo khung giờ.",
    ),
    (
        "Vì sao chọn Bizfly Cloud?",
        "Dữ liệu học sinh Việt Nam lưu tại Việt Nam; bắt đầu nhỏ, mở rộng dần; phù hợp team vận hành trong nước. "
        "Video lưu trên Object Storage (Bizfly); chi phí phát gắn lượt xem thực tế — có thể bổ sung CDN/stream chuyên biệt sau.",
    ),
]

FAQ = [
    (
        "Winbook MVP là gì, làm được gì?",
        f"Nền tảng web: đăng nhập, học video, làm đề, mua khóa, mã cào sách, admin báo cáo. "
        f"Xây trong ~{TOTAL_WEEKS} tuần (gồm thử nghiệm đầu và go-live).",
    ),
    (
        "Nên đọc tài liệu theo thứ tự nào?",
        "1) Tổng quan → 2) Roadmap & cost → 3) Module → 4) Hạ tầng → 5) Bảng giá.",
    ),
    (
        "MVP tốn bao nhiêu, 1,4 tỷ VND là gì?",
        f"MVP (giai đoạn 1) mục tiêu ~${MVP_TARGET_USD:,} USD. {roadmap_cost_usd_vnd()} là tổng đầu tư "
        f"cho toàn bộ lộ trình BRD (MVP + Phase 2/3/Future) — không phải chỉ riêng MVP.",
    ),
    (
        "Ai cung cấp video và đề?",
        "Winbook sản xuất nội dung; đội triển khai xây công cụ nhập và vận hành.",
    ),
    ("Có app điện thoại riêng không?", "Giai đoạn đầu: web trên điện thoại. App native có thể làm sau."),
    ("Có AI chấm bài / chatbot không?", "Giai đoạn MVP: gợi ý ôn theo quy tắc. AI chat/LLM là hướng mở rộng sau."),
    ("Thanh toán hỗ trợ gì?", "VNPay và VietQR trong MVP."),
    (
        "Phí xây phần mềm (engineering)?",
        f"${ENG_FEE_USD:,} — {ENG_MD_TOTAL} ngày công, chia 5 đợt theo tiến độ. Chi tiết mục Bảng giá.",
    ),
]


def esc(s: str) -> str:
    return html.escape(s or "", quote=True)


# Placeholders must survive html.escape (not &, <, >)
_BR_PH = "\uE000"
_CODE_PH_PREFIX = "\uE001"


def _is_internal_href(url: str) -> bool:
    u = (url or "").strip().lower()
    if not u or u.startswith("#"):
        return False
    return any(
        x in u
        for x in (
            ".md",
            ".xlsx",
            ".xls",
            "winbookweb",
            "docs/nsc",
            "scripts/",
            "python",
            ".html",
        )
    )


def md_inline(s: str) -> str:
    """Escape text for HTML, preserving intentional <br> and light Markdown."""
    if not s:
        return ""
    code_parts: list[str] = []

    def _stash_code(m: re.Match[str]) -> str:
        code_parts.append(m.group(1))
        return f"{_CODE_PH_PREFIX}{len(code_parts) - 1}\uE002"

    # Inline code first so `<br>` inside backticks stays literal
    s = re.sub(r"`([^`\n]+)`", _stash_code, s)
    s = re.sub(r"<br\s*/?>", _BR_PH, s, flags=re.IGNORECASE)
    s = html.escape(s, quote=True)
    s = s.replace(_BR_PH, "<br>")
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)

    def _link(m: re.Match[str]) -> str:
        label, url = m.group(1), m.group(2)
        if _is_internal_href(url):
            return label
        return f'<a href="{url}">{label}</a>'

    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _link, s)
    for i, part in enumerate(code_parts):
        snippet = part
        if any(x in snippet.lower() for x in (".md", ".xlsx", "winbookweb", "docs/nsc", "scripts/")):
            s = s.replace(f"{_CODE_PH_PREFIX}{i}\uE002", snippet)
        else:
            s = s.replace(f"{_CODE_PH_PREFIX}{i}\uE002", f"<code>{esc(part)}</code>")
    return s


def sanitize_presentation_html(fragment: str) -> str:
    """Strip meta references to source files — presentation only."""
    fragment = re.sub(
        r"<p><strong>Source of truth:.*?</strong></p>\s*",
        "",
        fragment,
        flags=re.I | re.S,
    )
    fragment = re.sub(
        r"<p>HTML trình bày:.*?</p>\s*",
        "",
        fragment,
        flags=re.I | re.S,
    )
    for pat in (
        r"BRD\s*Ver\s*4",
        r"WinbookWeb_BRD[^\s<]*",
        r"docs/nsc",
    ):
        fragment = re.sub(pat, "", fragment, flags=re.I)
    return fragment


def parse_md(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    blocks: list[dict] = []
    current: dict | None = None
    in_fence = False
    fence_lang = ""
    fence_lines: list[str] = []

    def flush_para():
        nonlocal current
        if current and current.get("type") == "para" and current.get("lines"):
            current["html"] = "".join(f"<p>{md_inline(l)}</p>" for l in current["lines"] if l.strip())
            blocks.append(current)
            current = None

    def flush_fence():
        nonlocal in_fence, fence_lines, fence_lang
        if fence_lines or fence_lang:
            blocks.append({"type": "code", "lang": fence_lang, "text": "\n".join(fence_lines)})
        in_fence = False
        fence_lines = []
        fence_lang = ""

    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            if in_fence:
                flush_para()
                flush_fence()
            else:
                flush_para()
                if current and current.get("type") == "table":
                    blocks.append(current)
                    current = None
                fence_lang = stripped[3:].strip() or "text"
                fence_lines = []
                in_fence = True
            continue
        if in_fence:
            fence_lines.append(line)
            continue

        if line.startswith("# ") and not line.startswith("##"):
            flush_para()
            blocks.append({"type": "h1", "text": line[2:].strip()})
            continue
        if line.startswith("## "):
            flush_para()
            blocks.append({"type": "h2", "id": slug(line[2:]), "text": line[3:].strip()})
            continue
        if line.startswith("### "):
            flush_para()
            blocks.append({"type": "h3", "id": slug(line[4:]), "text": line[4:].strip()})
            continue
        if line.startswith("> "):
            flush_para()
            blocks.append({"type": "quote", "text": line[2:].strip()})
            continue
        if line.strip().startswith("|"):
            flush_para()
            if not current or current.get("type") != "table":
                current = {"type": "table", "rows": []}
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells and not all(re.match(r"^[-:]+$", c) for c in cells):
                current["rows"].append(cells)
            continue
        if line.strip():
            if not current or current.get("type") != "para":
                flush_para()
                current = {"type": "para", "lines": []}
            current["lines"].append(line.strip())
        else:
            flush_para()
            if current and current.get("type") == "table":
                blocks.append(current)
                current = None
    flush_para()
    if in_fence:
        flush_fence()
    if current:
        if current.get("type") == "table":
            blocks.append(current)
        elif current.get("type") == "para":
            current["html"] = "".join(f"<p>{md_inline(l)}</p>" for l in current.get("lines", []))
            blocks.append(current)
    normalize_all_tables_in_blocks(blocks)
    return blocks


def render_code_block(lang: str, text: str) -> str:
    """Fenced code from markdown — mermaid renders via mermaid.js."""
    body = text.strip()
    if not body:
        return ""
    if lang == "mermaid":
        safe = body.replace("&", "&amp;").replace("<", "&lt;")
        return f'<div class="mermaid-wrap"><pre class="mermaid">{safe}</pre></div>'
    return f'<pre class="code-block"><code>{esc(body)}</code></pre>'


def slug(s: str) -> str:
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE).strip().lower()
    return re.sub(r"[-\s]+", "-", s)[:80] or "section"


def table_html(rows: list[list[str]], responsive=True) -> str:
    if not rows:
        return ""
    rows = normalize_table_rows(rows)
    hdr, body = rows[0], rows[1:]
    th = "".join(f"<th>{md_inline(c)}</th>" for c in hdr)
    trs = []
    for r in body:
        pad = r + [""] * (len(hdr) - len(r))
        tds = "".join(f"<td>{md_inline(c)}</td>" for c in pad[: len(hdr)])
        trs.append(f"<tr>{tds}</tr>")
    wrap = ' class="table-wrap"' if responsive else ""
    return f'<div{wrap}><table><thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'


def biz_card(title: str, items: list[tuple[str, str]], example: str = "") -> str:
    dl = "".join(f"<dt>{esc(k)}</dt><dd>{md_inline(v)}</dd>" for k, v in items)
    ex = f'<p class="card-example">{md_inline(example)}</p>' if example else ""
    return f'<div class="summary-card"><h4>{esc(title)}</h4><dl class="info-dl">{dl}</dl>{ex}</div>'


def explain_epic_row(row: list[str]) -> str:
    if len(row) < 5:
        return ""
    eid, name = row[0], row[1]
    mod, dot, desc = (row[2], row[3], row[4]) if len(row) > 4 else ("", "", row[2] if len(row) > 2 else "")
    plain = EPIC_PLAIN.get(eid, ("", "", ""))
    items = [
        ("Chức năng", name),
        ("Mô tả", desc[:400] + ("…" if len(desc) > 400 else "")),
        ("Người dùng", plain[1] or "Theo vai trò BRD"),
        ("Giai đoạn", plain[2] or dot),
    ]
    return biz_card(f"{eid}: {plain[0] or name}", items)


def explain_feature_row(row: list[str]) -> str:
    if len(row) < 5:
        return ""
    epic, fid, tipo, name, desc = row[0], row[1], row[2], row[3], row[4]
    who = "Học sinh" if "User story" in tipo else "Đội kỹ thuật / Admin hệ thống"
    if "PH" in name or "phụ huynh" in desc.lower():
        who = "Phụ huynh, học sinh"
    if "Admin" in name or "CEO" in name or "Dashboard" in name:
        who = "Admin Winbook, ban lãnh đạo"
    if "Affiliate" in name or "CRM" in name or "Marketing" in name:
        who = "Marketing, sales, KOL"
    items = [
        ("Tên", name),
        ("Loại", tipo),
        ("Mô tả", desc[:500] + ("…" if len(desc) > 500 else "")),
        ("Người dùng", who),
        ("Epic", epic),
    ]
    return biz_card(fid, items)


def explain_assumption_row(row: list[str]) -> str:
    if len(row) < 3:
        return ""
    grp, assumption, detail = row[0], row[1], row[2]
    items = [
        ("Nhóm", grp),
        ("Giả định", assumption),
        ("Chi tiết", detail),
    ]
    if len(row) > 3 and row[3]:
        items.append(("Liên quan", row[3]))
    return biz_card(assumption, items)


def explain_risk_row(row: list[str]) -> str:
    if len(row) < 4:
        return ""
    rid, risk, like, impact, mit = row[0], row[1], row[2], row[3], row[4] if len(row) > 4 else ""
    items = [
        ("Rủi ro", risk),
        ("Khả năng", like),
        ("Tác động", impact),
        ("Giảm thiểu", mit),
    ]
    return biz_card(rid, items)


def explain_work_row(row: list[str], kind: str) -> str:
    if len(row) < 2:
        return ""
    if kind == "phase0" and len(row) >= 6:
        code, item, layer, effort, owner, out = row[0], row[1], row[2], row[3], row[4], row[5]
        items = [
            ("Hạng mục", item),
            ("Lớp công việc", layer),
            ("Effort", f"{effort} MD"),
            ("Phụ trách", owner),
            ("Kết quả bàn giao", out),
        ]
        return biz_card(code, items)
    if kind == "phase1" and len(row) >= 4:
        code, item, layer, effort = row[0], row[1], row[2], row[3]
        items = [
            ("Công việc", item),
            ("Phân loại", layer),
            ("Effort", f"{effort} MD"),
        ]
        return biz_card(code, items)
    if kind == "team" and len(row) >= 2:
        role, resp = row[0], row[1]
        items = [
            ("Vai trò", role),
            ("Trách nhiệm", resp[:600]),
            ("Headcount / Allocation", f"{row[2]} — {row[4]}" if len(row) > 4 else row[2] if len(row) > 2 else ""),
        ]
        return biz_card(role, items)
    return ""


PHASE0_MD = 24
PHASE1_MD = 256
RELEASE_MD = ENG_MD_TOTAL - PHASE0_MD - PHASE1_MD


def build_pricing_dashboard() -> str:
    """Một trang giá đủ để quyết định — không cần Excel."""
    infra_low = INFRA_MONTHLY_LOW * INFRA_MONTHS
    infra_high = INFRA_MONTHLY_HIGH * INFRA_MONTHS
    pay_rows = [
        ("M1 — Kick-off", "Ngày ký hợp đồng", "20%", ENG_FEE_USD * 0.20, "Team mobilized, BRD baseline"),
        ("M2 — Foundation", "Cuối W2", "15%", ENG_FEE_USD * 0.15, "M01+M02 staging, POC documented"),
        ("M3 — Learning core", "Cuối W6", "30%", ENG_FEE_USD * 0.30, "Video kiểm soát truy cập + Exam + QB demo"),
        ("M4 — MVP complete", "Cuối W10", "25%", ENG_FEE_USD * 0.25, f"{MVP_FN_COMMITTED} function AC, UAT start"),
        ("M5 — Go-live", "Sau UAT", "10%", ENG_FEE_USD * 0.10, "Production live, smoke pass"),
    ]
    pay_trs = "".join(
        f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td class=\"num\">{pct}</td>"
        f"<td class=\"num money\">${amt:,.2f}</td><td>{esc(note)}</td></tr>"
        for a, b, pct, amt, note in pay_rows
    )
    budget_rows = [
        (
            "Phí engineering MVP",
            f"{ENG_MD_TOTAL} MD × ${ENG_RATE_USD}/MD",
            f"${ENG_FEE_USD:,}",
            VENDOR_LABEL,
            "Số chốt trong hợp đồng",
        ),
        (
            "Hạ tầng 6 tháng đầu",
            "Bizfly + video storage/CDN + Cloudflare + email/monitoring",
            f"${infra_low:,} – ${infra_high:,}",
            "Winbook → vendor",
            f"~${INFRA_MONTHLY_LOW:,}–{INFRA_MONTHLY_HIGH:,}/tháng × {INFRA_MONTHS} tháng",
        ),
        ("Sản xuất content", "400 video + 20K câu hỏi + 100 tài liệu", "Ước lượng riêng", "Winbook", "Ngoài phí engineering"),
        ("Marketing & GTM", "Affiliate, KOL, soft launch, ads tháng 1", "Ước lượng riêng", "Winbook / agency", "Ngoài phí engineering"),
        ("Dự phòng ~15%", "Trễ scope, cert Apple, sandbox payment…", "Ước lượng riêng", "Winbook + Vendor", "Theo change request"),
        (
            "Gói Giai đoạn 1 — MVP",
            f"Engineering + triển khai (~{WEEKS_DEV} tuần)",
            f"~${MVP_TARGET_USD:,}",
            VENDOR_LABEL + " + Winbook (hạ tầng)",
            f"Engineering ${ENG_FEE_USD:,} + buffer ~${MVP_DEPLOY_BUFFER_USD:,}",
        ),
        (
            "Tổng roadmap sản phẩm (BRD)",
            "MVP + Phase 2 / 3 / Future theo BRD",
            roadmap_cost_usd_vnd(),
            "Winbook",
            f"Quy đổi @ {MVP_FX_VND:,} VND/USD — không chỉ riêng MVP",
        ),
    ]
    bud_trs = "".join(
        f"<tr><td><strong>{esc(a)}</strong></td><td>{esc(desc)}</td><td class=\"num money\">{esc(cost)}</td>"
        f"<td>{esc(who)}</td><td class=\"note-col\">{esc(note)}</td></tr>"
        for a, desc, cost, who, note in budget_rows
    )
    return f"""
<section id="bang-gia-day-du" class="pricing-dashboard">
  <div class="pricing-hero-stats">
    <div class="ph-stat primary">
      <span class="ph-label">MVP (Giai đoạn 1)</span>
      <span class="ph-value">~${MVP_TARGET_USD:,}</span>
      <span class="ph-formula">Engineering ${ENG_FEE_USD:,} · {WEEKS_DEV}W build</span>
    </div>
    <div class="ph-stat">
      <span class="ph-label">Roadmap BRD</span>
      <span class="ph-value">~${ROADMAP_TOTAL_USD:,}</span>
      <span class="ph-formula">{fmt_vnd_ty(ROADMAP_TOTAL_VND_IMPL)} · MVP + Phase 2/3/Future</span>
    </div>
    <div class="ph-stat">
      <span class="ph-label">Timeline</span>
      <span class="ph-value">{TOTAL_WEEKS}W</span>
      <span class="ph-formula">Phase 0 ({WEEKS_DISCOVERY}W) + build + UAT</span>
    </div>
  </div>

  <div class="pricing-card highlight-card" id="gia-engineering">
    <h3>Phí engineering MVP</h3>
    <p class="pricing-card-lead">{MVP_FN_COMMITTED} function · 12 module · fixed scope</p>
    <table class="pricing-table">
      <thead><tr><th>Giai đoạn</th><th>Thời gian</th><th>Effort</th><th>Đơn giá</th><th class="money-col">Thành tiền (USD)</th></tr></thead>
      <tbody>
        <tr><td>Phase 0 — Discovery &amp; POC</td><td>{WEEKS_DISCOVERY} tuần</td><td class="num">{PHASE0_MD} MD</td><td class="num">${ENG_RATE_USD}/MD</td><td class="num money"><strong>${PHASE0_MD * ENG_RATE_USD:,}</strong></td></tr>
        <tr><td>Phase 1 — MVP build</td><td>{WEEKS_DEV} tuần</td><td class="num">{PHASE1_MD} MD</td><td class="num">${ENG_RATE_USD}/MD</td><td class="num money"><strong>${PHASE1_MD * ENG_RATE_USD:,}</strong></td></tr>
        <tr><td>UAT, Go-live, Hyper-care</td><td>2 tuần</td><td class="num">{RELEASE_MD} MD</td><td class="num">${ENG_RATE_USD}/MD</td><td class="num money"><strong>${RELEASE_MD * ENG_RATE_USD:,}</strong></td></tr>
        <tr class="total-row"><td colspan="4"><strong>TỔNG PHÍ ENGINEERING</strong></td><td class="num money"><strong>${ENG_FEE_USD:,}</strong></td></tr>
      </tbody>
    </table>
    <p class="pricing-note">Team 6.5 FTE. Không gồm app native, AI chatbot.</p>
  </div>

  <div class="pricing-card" id="gia-thanh-toan">
    <h3>Lịch thanh toán</h3>
    <p class="pricing-card-lead">5 milestone · ${ENG_FEE_USD:,} engineering</p>
    <table class="pricing-table">
      <thead><tr><th>Milestone</th><th>Thời điểm</th><th>%</th><th class="money-col">Số tiền (USD)</th><th>Điều kiện (tóm tắt)</th></tr></thead>
      <tbody>{pay_trs}
      <tr class="total-row"><td colspan="3"><strong>Tổng</strong></td><td class="num money"><strong>${ENG_FEE_USD:,}</strong></td><td>USD hoặc VND (tỷ giá Vietcombank ngày TT)</td></tr>
      </tbody>
    </table>
  </div>

  <div class="pricing-card" id="gia-toan-du-an">
    <h3>Ngân sách &amp; ai trả</h3>
    <p class="pricing-card-lead">{ROADMAP_TOTAL_VND_LABEL} = tổng roadmap BRD, không chỉ MVP</p>
    <table class="pricing-table">
      <thead><tr><th>Hạng mục</th><th>Mô tả</th><th class="money-col">Chi phí</th><th>Ai chi trả</th><th>Ghi chú</th></tr></thead>
      <tbody>{bud_trs}</tbody>
    </table>
  </div>

  <div class="pricing-card secondary-card" id="gia-tham-chieu-vai-tro">
    <h3>Đơn giá vai trò (tham chiếu)</h3>
    <p class="pricing-card-lead">Hợp đồng tính theo {ENG_MD_TOTAL} MD × ${ENG_RATE_USD}/MD</p>
    {build_cost_role_rates_reference().replace('investment-mini', 'pricing-subtable').replace('<h4>Đơn giá theo vai trò (USD) — bảng tham chiếu</h4>', '')}
  </div>

  <div class="pricing-quick-ref">
    <h3>Công thức nhanh</h3>
    <ul>
      <li>Engineering: ${ENG_FEE_USD:,} = {ENG_MD_TOTAL} × ${ENG_RATE_USD}</li>
      <li>Hạ tầng 6 tháng: ~${infra_low:,}–${infra_high:,} (Winbook → vendor)</li>
      <li>MVP: ~${MVP_TARGET_USD:,}</li>
      <li>Roadmap BRD: {roadmap_cost_usd_vnd()} (@ {MVP_FX_VND:,} VND/USD)</li>
    </ul>
  </div>
</section>
"""


def build_roadmap_cost_section() -> str:
    data = _roadmap_data()
    table = build_roadmap_html_table(data["rows"])
    analysis = data["analysis"]
    cost_rows = "".join(
        f"<tr><td>{esc(label)}</td><td class=\"num\">{cnt}</td><td>{esc(usd)}</td><td>{esc(vnd)}</td></tr>"
        for label, cnt, usd, vnd in cost_allocation(analysis)
    )
    unsupported = data["unsupported"]
    uns_block = (
        "<p>Không phát hiện hạng mục ngoài BRD trong proposal.</p>"
        if not unsupported
        else "<ul>"
        + "".join(f"<li>{esc(f)}: {esc(t)}</li>" for f, t, _ in unsupported)
        + "</ul>"
    )
    return f"""
<section id="roadmap-brd" class="proposal-section">
  <div class="highlight-box">
    <ul class="check-list compact">
      <li><strong>MVP:</strong> ~${MVP_TARGET_USD:,} · {MVP_FN_COMMITTED} function · {WEEKS_DEV} tuần</li>
      <li><strong>Roadmap BRD:</strong> {roadmap_cost_usd_vnd()} (MVP + Phase 2/3/Future)</li>
    </ul>
  </div>
  <h3>Roadmap theo Epic</h3>
  {table}
  <h3>Phân bổ chi phí theo nhóm Function</h3>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Nhóm BRD</th><th>Function</th><th>USD</th><th>VND</th></tr></thead>
    <tbody>{cost_rows}</tbody>
  </table></div>
  {uns_block}
</section>
"""


def build_cost_investment_overview() -> str:
    """Tóm tắt «WINBOOK - TỔNG ĐẦU TƯ DỰ ÁN» — góc nhìn nghiệp vụ."""
    return f"""
<div class="investment-overview" id="cost-tom-tat-dau-tu">
  <p class="investment-lead">
    <strong>Giai đoạn 1 (MVP)</strong> mục tiêu ~${MVP_TARGET_USD:,}. <strong>{ROADMAP_TOTAL_VND_LABEL}</strong> là tổng lộ trình sản phẩm theo BRD (MVP + mở rộng).
    Engineering khóa <strong>{MVP_FN_COMMITTED} function</strong> (12 module).
  </p>
  <div class="investment-stats">
    <div class="inv-stat highlight">
      <span class="inv-n">~${MVP_TARGET_USD:,}</span>
      <span class="inv-l">Giai đoạn 1 — MVP</span>
      <span class="inv-hint">Engineering ${ENG_FEE_USD:,} + triển khai</span>
    </div>
    <div class="inv-stat highlight">
      <span class="inv-n">{ROADMAP_TOTAL_VND_LABEL}</span>
      <span class="inv-l">Tổng roadmap BRD</span>
      <span class="inv-hint">Không chỉ riêng MVP</span>
    </div>
    <div class="inv-stat">
      <span class="inv-n">${ENG_FEE_USD:,}</span>
      <span class="inv-l">Phí engineering — {VENDOR_LABEL}</span>
      <span class="inv-hint">{ENG_MD_TOTAL} MD × ${ENG_RATE_USD}/MD</span>
    </div>
    <div class="inv-stat">
      <span class="inv-n">{TOTAL_WEEKS} tuần</span>
      <span class="inv-l">Thời gian giao hàng</span>
      <span class="inv-hint">{WEEKS_DISCOVERY}W Discovery + {WEEKS_DEV}W build + UAT</span>
    </div>
  </div>
  <div class="investment-split">
    <div class="split-col vendor">
      <h4>{VENDOR_LABEL} — triển khai</h4>
      <ul>
        <li><strong>${ENG_FEE_USD:,} USD</strong> — {MVP_FN_COMMITTED} function (12 module), hyper-care 2 tuần.</li>
        <li>Thanh toán <strong>5 milestone</strong> theo tiến độ.</li>
        <li>Setup cloud (IaC), tích hợp thanh toán — <em>không</em> gồm tiền thuê server hàng tháng.</li>
      </ul>
    </div>
    <div class="split-col winbook">
      <h4>Winbook tự chi</h4>
      <ul>
        <li><strong>Hạ tầng</strong> ~${INFRA_MONTHLY_LOW:,}–${INFRA_MONTHLY_HIGH:,}/tháng × {INFRA_MONTHS} tháng (Bizfly, video storage/CDN, Cloudflare…).</li>
        <li><strong>Content</strong> — video, câu hỏi, tài liệu.</li>
        <li><strong>Marketing &amp; GTM</strong> — KOL, ads, affiliate.</li>
        <li><strong>Contingency ~15%</strong> — dự phòng rủi ro tích hợp, content.</li>
      </ul>
    </div>
  </div>
  <div class="cost-stack-wrap">
    <h4>Thành phần ngân sách (minh họa tỷ trọng)</h4>
    <p class="inv-hint-block">Chỉ <strong>engineering</strong> có số USD cố định; các hạng mục còn lại Winbook quản lý riêng.</p>
    <div class="cost-stack" role="img" aria-label="Engineering {ENG_FEE_USD} USD">
      <div class="stack-seg eng" style="--w:35%"><span>Engineering<br><strong>${ENG_FEE_USD:,}</strong></span></div>
      <div class="stack-seg infra" style="--w:18%"><span>Hạ tầng 6 tháng<br><em>Winbook → vendor</em></span></div>
      <div class="stack-seg content" style="--w:28%"><span>Content<br><em>Winbook</em></span></div>
      <div class="stack-seg mkt" style="--w:17%"><span>Marketing<br><em>Winbook</em></span></div>
      <div class="stack-seg buffer" style="--w:15%"><span>Dự phòng ~15%<br><em>Joint</em></span></div>
    </div>
    <p class="stack-total">Tổng roadmap BRD: <strong>{ROADMAP_TOTAL_VND_LABEL}</strong> · Giai đoạn 1 MVP: <strong>~${MVP_TARGET_USD:,}</strong>.</p>
  </div>
  <p class="inv-hint-block">Bảng số chốt: <a href="#bang-gia-day-du"><strong>Bảng giá đầy đủ</strong></a> (menu bên trái).</p>
</div>
"""


def build_cost_role_rates_reference() -> str:
  rows = [
      ("Tech Lead / Architect", "Senior", "1.0", ROLE_DAILY_RATES_USD["tech lead / architect"]),
      ("Senior Full-stack Developer", "Senior", "2.0", ROLE_DAILY_RATES_USD["senior full-stack developer"]),
      ("Full-stack Developer", "Mid", "2.0", ROLE_DAILY_RATES_USD["full-stack developer"]),
      ("Product Owner / BA", "Senior", "0.5", ROLE_DAILY_RATES_USD["product owner / ba"]),
      ("QA Engineer", "Mid", "0.5", ROLE_DAILY_RATES_USD["qa engineer"]),
      ("DevOps Engineer", "Senior", "0.25", ROLE_DAILY_RATES_USD["devops engineer"]),
  ]
  trs = []
  subtotal = 0.0
  for role, sen, fte_s, rate in rows:
      fte = float(fte_s)
      monthly = fte * rate * DAYS_PER_MONTH
      subtotal += monthly
      trs.append(
          f"<tr><td>{esc(role)}</td><td>{esc(sen)}</td><td>{fte_s}</td>"
          f"<td>${rate}</td><td>{DAYS_PER_MONTH}</td><td>${monthly:,.0f}</td></tr>"
      )
  return f"""
<div class="investment-mini">
  <h4>Đơn giá theo vai trò (USD) — bảng tham chiếu</h4>
  <table class="mini-table">
    <thead><tr><th>Vai trò</th><th>Cấp</th><th>FTE</th><th>Đơn giá/ngày</th><th>Ngày/tháng</th><th>Chi phí tháng*</th></tr></thead>
    <tbody>{"".join(trs)}
    <tr class="total-row"><td colspan="5">Tổng nominal (full-load mix)</td><td><strong>${subtotal:,.0f}</strong></td></tr>
    </tbody>
  </table>
  <p class="inv-hint-block">*Hợp đồng tính theo <strong>{ENG_MD_TOTAL} MD × ${ENG_RATE_USD}/MD</strong> (mục ①), không nhân đơn giá từng vai trò hàng tháng.</p>
</div>
"""


def build_cost_engineering_breakdown() -> str:
    return f"""
<div class="investment-mini">
  <h4>Engineering fee — chia theo giai đoạn</h4>
  <table class="mini-table">
    <thead><tr><th>Giai đoạn</th><th>Thời gian</th><th>Effort</th><th>Đơn giá</th><th>Thành tiền</th></tr></thead>
    <tbody>
      <tr><td>Phase 0 — Discovery &amp; POC</td><td>2 tuần (Sprint 0)</td><td>18 MD</td><td>${ENG_RATE_USD}/MD</td><td><strong>$1,710</strong></td></tr>
      <tr><td>Phase 1 — Build, UAT &amp; Go-live</td><td>20 tuần (Sprint 1–8)</td><td>581 MD</td><td>${ENG_RATE_USD}/MD</td><td><strong>$55,195</strong></td></tr>
      <tr class="total-row"><td colspan="4">Tổng engineering (fixed scope)</td><td><strong>${ENG_FEE_USD:,}</strong></td></tr>
    </tbody>
  </table>
  <p class="inv-hint-block">Gồm hyper-care 4 tuần sau go-live. Không gồm app native, AI chatbot, marketplace giáo viên (Đợt 2–3).</p>
</div>
"""


def build_cost_payment_timeline() -> str:
    rows = [
        ("M1 — Kick-off", "Ngày ký HĐ", "20%", 11_381),
        ("M2 — Phase 0 xong", "Cuối tuần 2", "15%", 8_535.75),
        ("M3 — Mid-build", "Cuối tuần 10", "25%", 14_226.25),
        ("M4 — Feature complete", "Cuối tuần 14", "25%", 14_226.25),
        ("M5 — Go-live", "Cuối tuần 18", "10%", 5_690.50),
        ("M6 — Hyper-care xong", "Cuối tuần 22", "5%", 2_845.25),
    ]
    trs = "".join(
        f"<tr><td>{esc(n)}</td><td>{esc(w)}</td><td>{pct}</td><td>${amt:,.2f}</td></tr>"
        for n, w, pct, amt in rows
    )
    return f"""
<div class="investment-mini">
  <h4>Lịch thanh toán engineering (tóm tắt)</h4>
  <table class="mini-table">
    <thead><tr><th>Milestone</th><th>Thời điểm</th><th>% phí eng.</th><th>Số tiền (USD)</th></tr></thead>
    <tbody>{trs}<tr class="total-row"><td colspan="3">Tổng</td><td><strong>${ENG_FEE_USD:,}</strong></td></tr></tbody>
  </table>
  <p class="inv-hint-block">Thanh toán USD hoặc VND theo tỷ giá Vietcombank ngày thanh toán. Mỗi đợt gắn tiêu chí nghiệm thu cụ thể (POC pass, demo staging, go-live…).</p>
</div>
"""


def cost_section_intro(h2: str) -> str:
    h = h2.upper()
    if "WINBOOK" in h and "TỔNG ĐẦU TƯ" in h and "ENGINEERING FEE" not in h and "INFRA" not in h:
        return ""  # overview block thay section-lead
    if h.startswith("1."):
        return (
            '<p class="section-lead">Bảng <strong>đơn giá ngày (USD)</strong> tham chiếu theo cấp bậc cho '
            f"<strong>team tinh gọn 6.5 FTE</strong> (Tech Lead, full-stack, PO/BA, QA, DevOps). "
            f"Chi phí tháng = FTE × đơn giá × {DAYS_PER_MONTH} ngày/tháng. "
            f"<strong>Thanh toán thực tế</strong> theo gói cố định mục 2: "
            f"<strong>{ENG_MD_TOTAL} MD × ${ENG_RATE_USD}/MD = ${ENG_FEE_USD:,}</strong>."
        )
    if "ENGINEERING FEE" in h:
        return (
            f'<p class="section-lead">Phí engineering MVP — <strong>{MVP_FN_COMMITTED} function</strong>, 12 module. '
            f"Đơn giá cố định <strong>{ENG_MD_TOTAL} ngày công × ${ENG_RATE_USD}/MD</strong>."
        )
    if "INFRA" in h and "CONTENT" in h:
        return (
            '<p class="section-lead"><strong>Bảng tổng hợp toàn bộ tiền cần cho MVP</strong> — '
            "chỉ dòng Engineering có số USD chốt; các dòng còn lại Winbook tự ước lượng/chi với đối tác."
        )
    if h.startswith("4."):
        return (
            f'<p class="section-lead">Winbook <strong>không cần trả một lần</strong> ${ENG_FEE_USD:,}: '
            "chia 5 milestone, mỗi đợt chỉ thanh toán khi đạt tiêu chí nghiệm thu."
        )
    return f'<p class="section-lead">Chi tiết mục «{esc(h2)}» theo Implementation Proposal.</p>'


def explain_cost_row(hdr: list[str], row: list[str]) -> str:
    if not row or not row[0]:
        return ""
    if "subtotal" in row[0].lower():
        return ""
    items = [(h, v) for h, v in zip(hdr, row) if v and v != "—"]
    if not items:
        return ""
    return biz_card(row[0], items)


def section_intro(h2: str, file_key: str) -> str:
    return ""


def render_blocks(
    blocks: list[dict],
    file_key: str,
    *,
    include_tables: bool = True,
    feature_render: str = "cards",
    minimal_intros: bool = False,
) -> str:
    out: list[str] = []
    depth = 0
    skip_section = False

    def close_sections(target: int):
        nonlocal depth, out
        while depth > target:
            out.append("</div>")
            depth -= 1

    for b in blocks:
        t = b["type"]
        if t == "h1":
            continue
        if t == "h2":
            close_sections(0)
            sid = b.get("id", slug(b["text"]))
            h2_text = b["text"]
            if file_key == "readme" and sid in README_SKIP_H2:
                skip_section = True
                continue
            if file_key == "features" and "brd-ver4-full" in sid:
                skip_section = True
                continue
            if file_key == "overview" and "brd-ver4" in sid:
                h2_text = re.sub(r"\s*\(BRD Ver4\)", "", h2_text, flags=re.I)
                h2_text = re.sub(r"\s*—\s*BRD Ver4.*", "", h2_text, flags=re.I)
            skip_section = False
            out.append(f'<h2 id="{file_key}-{sid}">{md_inline(h2_text)}</h2>')
            if not minimal_intros:
                if file_key == "cost":
                    out.append(cost_section_intro(h2_text))
                    hu = h2_text.upper()
                    if "WINBOOK" in hu and "TỔNG ĐẦU TƯ" in hu and "ENGINEERING FEE" not in hu and "INFRA" not in hu:
                        out.append(build_cost_investment_overview())
                    elif h2_text.strip().startswith("1."):
                        out.append(
                            '<p class="pricing-pointer"><a href="#gia-tham-chieu-vai-tro">'
                            "<strong>→ Xem bảng đơn giá theo vai trò (mục ④)</strong></a></p>"
                        )
                    elif "ENGINEERING FEE" in hu:
                        out.append(
                            '<p class="pricing-pointer"><a href="#gia-engineering">'
                            "<strong>→ Xem phí engineering &amp; chia Phase 0 / Phase 1 (mục ①)</strong></a></p>"
                        )
                    elif "INFRA" in hu and "CONTENT" in hu:
                        out.append(
                            '<p class="pricing-pointer"><a href="#gia-toan-du-an">'
                            "<strong>→ Xem ngân sách toàn dự án — ai trả gì (mục ③)</strong></a></p>"
                        )
                    elif h2_text.strip().startswith("4."):
                        out.append(
                            '<p class="pricing-pointer"><a href="#gia-thanh-toan">'
                            "<strong>→ Xem lịch thanh toán 5 milestone (mục ②)</strong></a></p>"
                        )
                else:
                    out.append(section_intro(h2_text, file_key))
            elif file_key == "cost":
                hu = h2_text.upper()
                if "WINBOOK" in hu and "TỔNG ĐẦU TƯ" in hu and "ENGINEERING FEE" not in hu and "INFRA" not in hu:
                    out.append(build_cost_investment_overview())
            out.append('<div class="section-body">')
            depth = 1
            continue
        if skip_section:
            continue
        if t == "h3":
            close_sections(1)
            sid = b.get("id", slug(b["text"]))
            out.append(f'<h3 id="{file_key}-{sid}">{md_inline(b["text"])}</h3>')
            out.append('<div class="section-body nested">')
            depth = 2
            continue
        if t == "quote":
            continue
        elif t == "para":
            out.append(b.get("html", ""))
        elif t == "code":
            out.append(render_code_block(b.get("lang", "text"), b.get("text", "")))
        elif t == "table":
            if not include_tables:
                continue
            rows = b["rows"]
            if not rows:
                continue
            hdr0 = rows[0][0] if rows[0] else ""
            cards = []
            if file_key == "epics" and hdr0 == "Epic ID":
                for r in rows[1:]:
                    cards.append(explain_epic_row(r))
            elif file_key == "features" and hdr0 == "Epic":
                if feature_render == "table":
                    out.append(
                        '<details class="tech-table-wrap"><summary>Bảng Feature BRD ('
                        f"{len(rows) - 1} dòng)</summary>"
                        + table_html(rows)
                        + "</details>"
                    )
                    continue
                for r in rows[1:]:
                    cards.append(explain_feature_row(r))
            elif file_key == "assumptions" and hdr0 == "Nhóm":
                for r in rows[1:]:
                    cards.append(explain_assumption_row(r))
            elif file_key == "risks" and hdr0 == "#":
                for r in rows[1:]:
                    if r[0] not in ("Critical", "High", "Medium", "Low"):
                        cards.append(explain_risk_row(r))
            elif file_key == "phase0" and rows[0][0] == "#":
                for r in rows[1:]:
                    if r[0] and not str(r[0]).startswith("Phase"):
                        cards.append(explain_work_row(r, "phase0"))
            elif file_key == "phase1":
                for r in rows[1:]:
                    if r[0] and not str(r[0]).startswith("Subtotal") and "Total" not in str(r[0]):
                        if re.match(
                            r"^[A-Z]-\d+|^F-\d+|^PM-\d+|^L-\d+|^X-\d+|^D-\d+|^U-\d+|^M-\d+|^S-\d+|^P-\d+|^E-\d+|^V-\d+|^K-\d+|^C-\d+|^A-\d+",
                            str(r[0]),
                        ):
                            cards.append(explain_work_row(r, "phase1"))
            elif file_key == "team" and hdr0 == "Vai trò":
                for r in rows[1:]:
                    cards.append(explain_work_row(r, "team"))
            elif file_key == "overview" and hdr0 == "Hạng mục":
                for r in rows[1:]:
                    items = [("Hạng mục", r[0]), ("Mô tả", r[1] if len(r) > 1 else "")]
                    cards.append(biz_card(r[0], items))
            elif file_key == "overview" and hdr0 == "Layer":
                for r in rows[1:]:
                    items = [
                        ("Lớp", r[0]),
                        ("Công nghệ", r[1] if len(r) > 1 else ""),
                        ("Lý do chọn", r[2] if len(r) > 2 else ""),
                    ]
                    cards.append(biz_card(r[0], items, "Giúp đội vận hành biết phần nào phục vụ học sinh, phần nào phục vụ admin."))
            elif file_key == "cost":
                hdr = rows[0]
                hdr_joined = " ".join(hdr).lower()
                for r in rows[1:]:
                    if not r[0] or r[0] == "---":
                        continue
                    if r[0] == hdr[0]:
                        continue
                    if r[0] in ("Milestone", "Vai trò", "Hạng mục"):
                        continue
                    if "phase" in hdr_joined and r[0].startswith("Grand Total"):
                        continue  # đã có bảng tóm tắt mục 2
                    if "milestone" in hdr_joined and r[0].startswith("Tổng Engineering"):
                        continue
                    card = explain_cost_row(hdr, r)
                    if card:
                        cards.append(card)
            if cards:
                out.append('<div class="biz-grid">' + "".join(c for c in cards if c) + "</div>")
            out.append('<details class="source-details"><summary>Bảng chi tiết</summary>')
            out.append(table_html(rows))
            out.append("</details>")
    close_sections(0)
    return "\n".join(out)


def flow_diagram(title: str, steps: list[tuple[str, str]]) -> str:
    """Offline HTML flow: (label, description)."""
    items = "".join(
        f'<div class="flow-step"><strong>{esc(l)}</strong><span>{esc(d)}</span></div>'
        + ('<div class="flow-arrow" aria-hidden="true">↓</div>' if i < len(steps) - 1 else "")
        for i, (l, d) in enumerate(steps)
    )
    return f'<div class="flow-chart"><h4 class="flow-title">{esc(title)}</h4>{items}</div>'


FLOW_SYSTEM = flow_diagram(
    "Luồng tổng thể Winbook",
    [
        ("Input — Người dùng & nội dung", "Học sinh/phụ huynh truy cập web; Winbook cung cấp video, câu hỏi, mã cào."),
        ("Process — Nền tảng", "Đăng nhập → học video / làm đề → mua khóa & thanh toán (nếu cần)."),
        ("Output — Kết quả", "Báo cáo tiến độ cho gia đình; doanh thu & dashboard cho CEO/admin."),
    ],
)

FLOW_PAYMENT = flow_diagram(
    "Luồng thanh toán (nghiệp vụ)",
    [
        ("Input", "Khách chọn sản phẩm trên Winbook, nhập voucher (nếu có)."),
        ("Process", "Chuyển sang VNPay / MoMo / ZaloPay / VietQR → khách xác nhận trên app ngân hàng."),
        ("Process", "Cổng gửi webhook về Winbook → đối soát (SePay với VietQR)."),
        ("Output", "Đơn thành công → mở khóa học / cộng credit → email & thông báo chuông."),
    ],
)

FLOW_LEARN = flow_diagram(
    "Luồng học & thi",
    [
        ("Đăng nhập", "Xác thực tài khoản, tối đa 3 thiết bị."),
        ("Khóa học & cây kiến thức", "Chọn môn/chương theo cấu trúc thư mục."),
        ("Xem video", "Kiểm soát truy cập + link phát có thời hạn; lưu tiến độ 2–3 phút."),
        ("Làm đề thi", "6 loại câu hỏi; chấm tự động; báo cáo lỗ hổng."),
        ("Gợi ý ôn (rule-based)", "Đề xuất video/đề theo điểm yếu — không dùng AI chat Đợt 1."),
    ],
)

FLOW_CLOUD = flow_cloud_mvp_html()


def module_plain_card(row: tuple) -> str:
    mid, title, plain, purpose, benefits, users, risks, example, flow_title, flow_steps = row
    items = [
        ("Mục đích", purpose),
        ("Lợi ích", benefits),
        ("Người dùng", users),
        ("Nếu thiếu", risks),
    ]
    flow = flow_diagram(flow_title, list(flow_steps))
    return (
        f'<article class="module-card" id="mod-{slug(mid)}">'
        f'<span class="module-code">{esc(mid)}</span>'
        f"<h3>{esc(title)}</h3>"
        f'<p class="module-lead">{esc(plain)}</p>'
        + biz_card("Chi tiết", items, example)
        + flow
        + "</article>"
    )


def build_modules_section() -> str:
    cards = "".join(module_plain_card(r) for r in _MODULES_RAW)
    return f"""
<section id="giai-thich-module" class="doc-section highlight-section">
  <h2>Giải thích từng module</h2>
  <p class="lead">Winbook gồm <strong>12 module</strong> trong giai đoạn MVP — mỗi module là một khối việc rõ ràng. "
  "Phần dưới diễn giải ngắn gọn theo góc nhìn vận hành; bảng chi tiết kỹ thuật nằm ở cuối tài liệu.</p>
  <div class="module-guide-list">{cards}</div>
</section>
"""


def build_infrastructure_section() -> str:
    stages = "".join(
        f'<div class="stage-card"><h4>{esc(name)}</h4>'
        f'<p class="stage-ccu">{esc(ccu)}</p>'
        f'<p class="stage-tag">{esc(tag)}</p>'
        f'<p>{esc(detail)}</p>'
        f'<p class="stage-cost"><em>{esc(cost)}</em></p></div>'
        for name, ccu, tag, detail, cost in INFRA_STAGES
    )
    decision = "".join(
        f'<div class="faq-item"><h4>{esc(q)}</h4><p>{esc(a)}</p></div>'
        for q, a in DECISION_FAQ
    )
    return f"""
<div class="proposal-section">
  <div class="highlight-box">
    <p>Bắt đầu nhỏ, scale theo CCU thực tế — chi phí video gắn lượt xem.</p>
  </div>
  <h3>Kiến trúc cloud</h3>
  {FLOW_CLOUD}
  <h3>Giai đoạn mở rộng</h3>
  <div class="stage-grid">{stages}</div>
  <h3>Scale up / down</h3>
  <ul class="check-list compact">
    <li><strong>Scale up:</strong> Tăng tài nguyên trước đợt thi đông</li>
    <li><strong>Scale down:</strong> Giảm cấu hình khi ít người dùng</li>
    <li><strong>Video:</strong> Storage/egress theo lượt xem — <a href="#view/video" data-nav="video">Video Delivery</a></li>
  </ul>
  <h3>FAQ hạ tầng</h3>
  <div class="faq-list">{decision}</div>
</div>
"""

TIMELINE_HTML = f"""
<div class="timeline-bar" role="list">
  <div class="tl-phase" style="--w:10%"><span>W0</span><small>Discovery {WEEKS_DISCOVERY}W</small></div>
  <div class="tl-phase" style="--w:55%"><span>W1-6</span><small>Foundation + Learning core</small></div>
  <div class="tl-phase" style="--w:25%"><span>W7-10</span><small>Commerce + Admin + UAT</small></div>
  <div class="tl-phase" style="--w:10%"><span>+2W</span><small>Go-live + Hyper-care</small></div>
</div>
<p class="flow-desc">Tổng <strong>{ENG_MD_TOTAL} MD</strong> · <strong>{TOTAL_WEEKS} tuần</strong> — chi tiết Epic: Sprint Timeline.</p>
"""


def build_sidebar() -> str:
    items = ['<li><a href="#top">🏠 Trang chủ</a></li>']
    items.append('<li><a href="#tom-tat-he-thong">📊 Tổng quan hệ thống</a></li>')
    items.append('<li class="nav-sub"><a href="#giai-thich-module">→ Giải thích 12 module</a></li>')
    items.append('<li class="nav-sub"><a href="#video-delivery-mvp">→ Video &amp; phát bài (MVP)</a></li>')
    items.append('<li class="nav-sub"><a href="#ha-tang-bizfly">→ Hạ tầng &amp; chi phí cloud</a></li>')
    items.append('<li class="nav-sub"><a href="#quyet-dinh-ha-tang">→ Câu hỏi về đầu tư hạ tầng</a></li>')
    items.append('<li><a href="#roadmap-brd"><strong>🗓️ Roadmap &amp; Cost (BRD)</strong></a></li>')
    items.append('<li><a href="#bang-gia-day-du"><strong>💰 Bảng giá đầy đủ</strong></a></li>')
    items.append(f'<li class="nav-sub"><a href="#gia-engineering">→ Phí engineering (${ENG_FEE_USD:,})</a></li>')
    items.append('<li class="nav-sub"><a href="#gia-thanh-toan">→ Lịch thanh toán 5 milestone</a></li>')
    items.append('<li class="nav-sub"><a href="#gia-toan-du-an">→ Ngân sách toàn dự án</a></li>')
    for fname, key, icon, label in FILES_ORDER:
        if key == "cost":
            continue
        items.append(f'<li><a href="#file-{key}">{icon} {esc(label)}</a></li>')
    items.append(f'<li><a href="#file-cost">📎 Chi tiết đề xuất (phụ lục)</a></li>')
    items.append('<li class="sep"></li>')
    items.append('<li><a href="#so-do-tong-the">🗺️ Sơ đồ tổng thể</a></li>')
    items.append('<li><a href="#glossary">📖 Thuật ngữ</a></li>')
    items.append('<li><a href="#faq">❓ FAQ</a></li>')
    return "<ul>" + "".join(items) + "</ul>"


def build_overview_section() -> str:
    return f"""
<section id="tom-tat-he-thong" class="doc-section highlight-section">
  <h2>Tổng quan hệ thống Winbook</h2>
  <p class="lead">Winbook là website giáo dục THPT: học sinh xem bài, làm đề thi, mua khóa; phụ huynh theo dõi tiến độ;
  ban lãnh đạo xem doanh thu và vận hành. Giai đoạn đầu gồm <strong>12 khối chức năng</strong> (module), xây trong khoảng
  <strong>{TOTAL_WEEKS} tuần</strong> với đội <strong>6,5 người</strong>.</p>
  <div class="stat-grid">
    <div class="stat"><span class="n">12</span><span class="l">Module MVP</span></div>
    <div class="stat"><span class="n">{MVP_FN_COMMITTED}</span><span class="l">Tính năng cam kết</span></div>
    <div class="stat"><span class="n">{TOTAL_WEEKS}</span><span class="l">Tuần (gồm thử &amp; go-live)</span></div>
    <div class="stat"><span class="n">~${MVP_TARGET_USD//1000}K</span><span class="l">USD giai đoạn 1 (MVP)</span></div>
  </div>
  <div class="overview-pricing-cta">
    <p><strong>Đọc tiếp:</strong> <a href="#giai-thich-module">Giải thích từng module</a> ·
    <a href="#roadmap-brd">Roadmap &amp; cost BRD</a> ·
    <a href="#video-delivery-mvp">Video MVP</a> ·
    <a href="#ha-tang-bizfly">Hạ tầng</a> ·
    <strong>MVP ~${MVP_TARGET_USD:,}:</strong> <a href="#gia-engineering">${ENG_FEE_USD:,}</a> engineering ·
    <a href="#bang-gia-day-du">Bảng giá đầy đủ →</a></p>
  </div>
  <h3>MVP được xây như thế nào?</h3>
  <ul class="concept-list">
    <li><strong>Tuần thử nghiệm đầu ({WEEKS_DISCOVERY} tuần):</strong> Thử xem video trên điện thoại, đăng nhập, thanh toán mẫu — tránh rủi ro khi làm hàng loạt.</li>
    <li><strong>Xây chính ({WEEKS_DEV} tuần):</strong> Lần lượt tài khoản → học &amp; thi → mua hàng → báo cáo admin.</li>
    <li><strong>Sau MVP:</strong> CRM, marketing nâng cao, tài liệu hệ thống… (106 tính năng để Phase 2).</li>
    <li><strong>Hạ tầng &amp; video:</strong> Dữ liệu tại Việt Nam (Bizfly); phát video qua kiểm soát truy cập MVP — <a href="#video-delivery-mvp">chi tiết video</a> · <a href="#ha-tang-bizfly">hạ tầng 4 giai đoạn</a>.</li>
  </ul>
  <h3>Luồng nghiệp vụ chính</h3>
  {FLOW_SYSTEM}
  <div class="flow-desc">
    <p><strong>Input:</strong> Học sinh/phụ huynh truy cập web; Winbook cung cấp video, câu hỏi, mã cào.</p>
    <p><strong>Process:</strong> Đăng nhập → học/xem thi → mua khóa (nếu cần) → hệ thống ghi nhận tiến độ & thanh toán.</p>
    <p><strong>Output:</strong> Báo cáo cho học sinh/phụ huynh; dashboard doanh thu cho CEO/admin.</p>
  </div>
</section>
"""


def build_closing_sections() -> str:
    gloss = "".join(f"<dt>{esc(t)}</dt><dd>{esc(d)}</dd>" for t, d in GLOSSARY)
    faq = "".join(f'<div class="faq-item"><h4>{esc(q)}</h4><p>{esc(a)}</p></div>' for q, a in FAQ)
    return f"""
<section id="so-do-tong-the" class="doc-section">
  <h2>Sơ đồ tổng thể hệ thống</h2>
  <h3>Luồng học tập</h3>
  {FLOW_LEARN}
  <h3>Luồng thanh toán (nghiệp vụ)</h3>
  {FLOW_PAYMENT}
  <h3>Lộ trình dự án ({TOTAL_WEEKS} tuần)</h3>
  {TIMELINE_HTML}
</section>
<section id="glossary" class="doc-section">
  <h2>Thuật ngữ (Glossary)</h2>
  <dl class="glossary-dl">{gloss}</dl>
</section>
<section id="faq" class="doc-section">
  <h2>Câu hỏi thường gặp (FAQ)</h2>
  <div class="faq-list">{faq}</div>
</section>
"""


def build_file_section(
    fname: str,
    key: str,
    icon: str,
    label: str,
    *,
    as_view: str | None = None,
    feature_render: str = "cards",
) -> str:
    path = NSC_DIR / fname
    if not path.exists():
        return ""
    blocks = parse_md(path)
    purpose = FILE_PURPOSE.get(key, "")
    body = render_blocks(
        blocks,
        key,
        include_tables=(key != "cost"),
        feature_render=feature_render if key == "features" else "cards",
        minimal_intros=bool(as_view),
    )
    extra = ""
    if key == "cover":
        body = (
            '<div class="biz-card"><h4>Trang bìa</h4>'
            "<dl class='biz-dl'>"
            "<dt>Chức năng</dt><dd>Trang bìa Implementation Proposal Winbook MVP.</dd>"
            "<dt>Dùng để</dt><dd>Trình bày khi gửi proposal cho Winbook (in hoặc PDF).</dd>"
            "<dt>Nội dung</dt><dd>Chỉ layout và hình ảnh thương hiệu — không có bảng số liệu.</dd>"
            "</dl></div>"
            + body
        )
    if key == "casestudy":
        body = (
            '<div class="biz-card"><h4>Case studies</h4>'
            "<dl class='biz-dl'>"
            "<dt>Chức năng</dt><dd>Tham chiếu triển khai tương tự (EdTech, payment, secure streaming).</dd>"
            "<dt>Trạng thái tài liệu</dt><dd>Trong bản đề xuất hiện chỉ có tiêu đề section — nội dung chi tiết có thể nằm ở slide hoặc tài liệu riêng.</dd>"
            "</dl></div>"
            + body
        )
    if key == "timeline":
        extra = TIMELINE_HTML if as_view else (
            TIMELINE_HTML + "<p class='flow-desc'>Bảng dưới đánh dấu ■ tuần nào Epic đang active — đọc kèm cột Effort (MD).</p>"
        )
    if key == "overview" and not as_view:
        extra = (
            '<p class="pricing-pointer">Phần kỹ thuật chi tiết — xem '
            '<a href="#ha-tang-bizfly">Hạ tầng Bizfly (mở rộng theo giai đoạn)</a> '
            'và <a href="#giai-thich-module">Giải thích 12 module</a>.</p>'
            + FLOW_CLOUD
        )
    elif key == "overview" and as_view:
        extra = FLOW_CLOUD
    if key == "epics" and not as_view:
        extra = (
            '<p class="pricing-pointer">Bảng Epic dưới đây là chi tiết triển khai. '
            'Muốn nắm nhanh theo module: xem <a href="#giai-thich-module">Giải thích từng module</a>.</p>'
        )
    if key == "features" and not as_view:
        extra = (
            '<div class="plain-callout"><p><strong>Bảng kỹ thuật đầy đủ</strong> — danh sách 380 tính năng với tiêu chí nghiệm thu. '
            'Tóm tắt dễ hiểu: <a href="#giai-thich-module">12 module MVP</a> phía trên.</p></div>'
        )
    if key == "cost" and not as_view:
        body = (
            '<div class="cost-appendix-inner">'
            + body
            + "</div>"
        )
    body = sanitize_presentation_html(body)
    if extra:
        extra = sanitize_presentation_html(extra)
    inner = f"""
  {extra}
  <div class="file-content">{body}</div>
""" if as_view else f"""
  <p class="file-purpose">{esc(purpose)}</p>
  {extra}
  <div class="file-content">{body}</div>
"""
    if as_view:
        return wrap_view(
            as_view,
            label,
            f'<a href="#view/overview" data-nav="overview">Overview</a> › Technical › {esc(label)}',
            inner,
            tech=True,
            subtitle=esc(purpose),
        )
    if key == "cost":
        return f"""
<section class="doc-section cost-appendix-wrap">
  <header class="file-header">
    <span class="file-icon">{icon}</span>
    <div>
      <p class="breadcrumb"><a href="#view/mvp-cost" data-nav="mvp-cost">Cost</a> › Phụ lục</p>
      <h2 id="file-cost">{esc(label)}</h2>
      <p class="file-purpose">{esc(purpose)}</p>
    </div>
  </header>
  <div class="file-content">{body}</div>
</section>
"""
    return f"""
<article id="file-{key}" class="file-section doc-section">
  <header class="file-header">
    <span class="file-icon">{icon}</span>
    <div>
      <p class="breadcrumb"><a href="#view/overview" data-nav="overview">Winbook</a> › {esc(label)}</p>
      <h2>{esc(label)}</h2>
      <p class="file-purpose">{esc(purpose)}</p>
    </div>
  </header>
  {extra}
  <div class="file-content">
    {body}
  </div>
</article>
"""


TECH_FILE_VIEW = {
    "overview": "tech-overview",
    "epics": "tech-epics",
    "features": "tech-features",
    "team": "tech-team",
    "timeline": "tech-timeline",
    "phase0": "tech-phase0",
    "phase1": "tech-phase1",
    "assumptions": "tech-assumptions",
    "risks": "tech-risks",
    "roadmap": "tech-roadmap-doc",
    "cost": "tech-cost-appendix",
    "casestudy": "tech-casestudy",
}


def build_ia_views() -> str:
    """All SPA view panels (Information Architecture)."""
    module_titles = {r[0]: r[1] for r in _MODULES_RAW}
    module_cards = {r[0]: module_plain_card(r) for r in _MODULES_RAW}
    features = parse_features_data(parse_md, NSC_DIR)

    cost_snippet = f"""
<div class="cost-stack-wrap">
  <div class="cost-stack" style="height:2.5rem">
    <div class="stack-seg eng" style="--w:75%">Eng ${ENG_FEE_USD:,}</div>
    <div class="stack-seg buffer" style="--w:25%">Buffer</div>
  </div>
  <p class="stack-total"><strong>MVP ~${MVP_TARGET_USD:,}</strong> · Engineering ${ENG_FEE_USD:,}</p>
</div>"""

    tech_chips = "".join(
        f"<span>{esc(t)}</span>"
        for t in (
            "Laravel API",
            "Vue/React SPA",
            "PostgreSQL",
            "Redis",
            "Bizfly Cloud",
            "Object Storage",
            "Cloudflare",
            "VNPay / VietQR",
        )
    )

    views: list[str] = []

    exec_body = build_executive_body(
        flow_system=FLOW_SYSTEM,
        timeline_html=TIMELINE_HTML,
        cost_snippet=cost_snippet,
        tech_chips=tech_chips,
        total_weeks=TOTAL_WEEKS,
        esc=esc,
    )
    views.append(wrap_view(
        "overview",
        "Tổng quan",
        "Project › Overview",
        exec_body,
        default=True,
        subtitle="Implementation Proposal — Winbook MVP",
    ))

    mvp_scope = f"""
<div class="highlight-box">
  <p>Web học tập + mua hàng + admin — <strong>12 module</strong>, <strong>{MVP_FN_COMMITTED} function</strong>, <strong>{TOTAL_WEEKS} tuần</strong>.</p>
</div>
<ul class="check-list">
  <li><strong>Discovery ({WEEKS_DISCOVERY}W):</strong> POC video, auth, payment sandbox</li>
  <li><strong>Build ({WEEKS_DEV}W):</strong> Account → Learning → Commerce → Admin</li>
  <li><strong>Phase 2+:</strong> {N_FEATURES_TOTAL - MVP_FN_COMMITTED} function backlog</li>
</ul>
<div class="kpi-grid">
  <div class="kpi-card"><span class="kpi-n">{N_EPICS}</span><span class="kpi-l">Epic</span></div>
  <div class="kpi-card"><span class="kpi-n">{len(_MODULES_RAW)}</span><span class="kpi-l">Module</span></div>
</div>
<a class="dash-link" href="#view/modules" data-nav="modules">Xem module →</a>
"""
    views.append(wrap_view(
        "mvp-scope",
        "MVP Scope",
        "Planning › Scope",
        mvp_scope,
        subtitle="Phạm vi cam kết giai đoạn 1 — 12 module BRD",
    ))

    views.append(wrap_view(
        "mvp-timeline",
        "MVP Timeline",
        "MVP › Timeline",
        TIMELINE_HTML
        + '<p class="dash-meta"><a href="#view/tech-timeline" data-nav="tech-timeline">Sprint timeline (BRD)</a></p>',
    ))

    views.append(wrap_view(
        "mvp-cost",
        "Cost & Investment",
        "Planning › Cost",
        build_pricing_dashboard(),
        subtitle=f"MVP ~${MVP_TARGET_USD:,} · Engineering ${ENG_FEE_USD:,}",
    ))

    modules_grid_body = build_modules_grid(module_titles, esc)
    views.append(wrap_view("modules", "Module Map", "Product › Modules", modules_grid_body, subtitle="12 module BRD — M01–M11, M15"))

    for gid, label, icon, mids, desc in BUSINESS_GROUPS:
        views.append(build_business_group_view(gid, label, icon, mids, desc, module_cards, module_titles, esc))

    for row in _MODULES_RAW:
        mid, title = row[0], row[1]
        vid = f"module-{mod_slug(mid)}"
        views.append(wrap_view(
            vid,
            f"{mid} — {title}",
            f'<a href="#view/modules" data-nav="modules">Modules</a> › {esc(title)}',
            module_cards[mid],
        ))

    views.append(build_feature_browser(features, esc))

    views.append(wrap_view(
        "infrastructure",
        "Infrastructure",
        "Product › Infrastructure",
        build_infrastructure_section(),
        subtitle="Bizfly Cloud — scale theo CCU và lượt xem video",
    ))

    views.append(wrap_view(
        "video",
        "Video Delivery MVP",
        "Infrastructure › Video",
        build_video_delivery_html_section(),
    ))

    views.append(wrap_view(
        "roadmap",
        "Product Roadmap",
        "Planning › Roadmap",
        build_roadmap_cost_section(),
        subtitle="Epic · Function · Phase theo BRD Ver4",
    ))

    for fname, key, icon, label in FILES_ORDER:
        if key == "cover":
            continue
        view_id = TECH_FILE_VIEW.get(key)
        if not view_id:
            continue
        feat_mode = "table" if key == "features" else "cards"
        sec = build_file_section(fname, key, icon, label, as_view=view_id, feature_render=feat_mode)
        if sec:
            views.append(sec)

    gloss = "".join(f"<dt>{esc(t)}</dt><dd>{esc(d)}</dd>" for t, d in GLOSSARY)
    faq = "".join(f'<div class="faq-item"><h4>{esc(q)}</h4><p>{esc(a)}</p></div>' for q, a in FAQ)
    views.append(wrap_view("glossary", "Thuật ngữ", "Reference", f'<dl class="glossary-dl">{gloss}</dl>'))
    views.append(wrap_view("faq", "FAQ", "Reference", f'<div class="faq-list">{faq}</div>'))

    tech_diagrams = wrap_view(
        "tech-diagrams",
        "Sơ đồ hệ thống",
        "Technical › Diagrams",
        f"<h3>Luồng học tập</h3>{FLOW_LEARN}<h3>Luồng thanh toán</h3>{FLOW_PAYMENT}",
        tech=True,
    )
    views.append(tech_diagrams)

    return "\n".join(views)


CSS = """
:root {
  --bg: #fafafa; --bg-subtle: #f4f4f5; --surface: #fff;
  --text: #18181b; --text-secondary: #52525b; --muted: #71717a;
  --border: #e4e4e7; --border-subtle: #f4f4f5;
  --accent: #5e6ad2; --accent-text: #5e6ad2; --accent-soft: #eef0ff;
  --sidebar-w: 280px; --radius: 8px; --radius-lg: 12px;
  --shadow-sm: 0 1px 2px rgba(0,0,0,.04);
  --shadow: 0 2px 8px rgba(0,0,0,.06);
  --shadow-lg: 0 8px 30px rgba(0,0,0,.12);
  --space-3: .75rem; --space-4: 1rem; --space-5: 1.25rem; --space-6: 1.5rem; --space-8: 2rem;
  --font: "Inter", ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
}
[data-theme="dark"] {
  --bg: #09090b; --bg-subtle: #18181b; --surface: #111113;
  --text: #fafafa; --text-secondary: #a1a1aa; --muted: #71717a;
  --border: #27272a; --border-subtle: #1f1f23;
  --accent: #818cf8; --accent-text: #a5b4fc; --accent-soft: #1e1b4b;
  --shadow-sm: 0 1px 2px rgba(0,0,0,.3);
  --shadow: 0 2px 8px rgba(0,0,0,.4);
  --shadow-lg: 0 8px 30px rgba(0,0,0,.5);
}
*, *::before, *::after { box-sizing: border-box; }
html { scroll-behavior: smooth; -webkit-font-smoothing: antialiased; }
body {
  margin: 0; font-family: var(--font); font-size: .9375rem; line-height: 1.6;
  color: var(--text); background: var(--bg);
}
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
.layout { display: flex; min-height: 100vh; }
.sidebar {
  position: fixed; left: 0; top: 0; bottom: 0; width: var(--sidebar-w);
  background: var(--surface); border-right: 1px solid var(--border);
  z-index: 100; transition: transform .25s ease;
}
.menu-toggle {
  display: none; position: fixed; bottom: 1rem; right: 1rem; z-index: 200;
  border-radius: 999px; padding: .55rem .85rem; box-shadow: var(--shadow-lg);
}

/* Typography */
.breadcrumb { font-size: .75rem; color: var(--muted); margin: 0 0 .35rem; letter-spacing: .01em; }
.breadcrumb a { color: var(--muted); }
.breadcrumb a:hover { color: var(--accent); }
.lead { color: var(--text-secondary); margin: 0 0 var(--space-4); font-size: 1rem; line-height: 1.6; }
.view-body h2 { font-size: 1.125rem; font-weight: 650; margin: var(--space-6) 0 var(--space-3); letter-spacing: -.02em; color: var(--text); }
.view-body h2:first-child { margin-top: 0; }
.view-body h3 { font-size: .8125rem; font-weight: 650; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); margin: var(--space-5) 0 var(--space-3); }
.view-body p { margin: 0 0 .85rem; color: var(--text-secondary); }
.check-list { margin: 0 0 var(--space-4); padding-left: 1.15rem; color: var(--text-secondary); }
.check-list li { margin-bottom: .4rem; }
.check-list.compact { font-size: .875rem; }

/* Buttons */
.btn {
  padding: .38rem .7rem; border-radius: 6px; border: 1px solid var(--border);
  background: var(--surface); color: var(--text-secondary); cursor: pointer;
  font-size: .8125rem; font-weight: 500; font-family: inherit; transition: background .12s;
}
.btn:hover { background: var(--bg-subtle); }
.btn-primary { background: var(--text); color: var(--surface); border-color: var(--text); }
.btn-primary:hover { opacity: .88; background: var(--text); }

/* Cards & callouts */
.summary-card, .biz-card {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius-lg); padding: var(--space-4) var(--space-5); margin: .65rem 0;
}
.summary-card h4, .biz-card h4 { margin: 0 0 .65rem; font-size: .8125rem; font-weight: 650; color: var(--text); letter-spacing: -.01em; }
.info-dl, .biz-dl { margin: 0; display: grid; gap: .45rem; }
.info-dl dt, .biz-dl dt { font-weight: 550; font-size: .6875rem; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); margin: 0; }
.info-dl dd, .biz-dl dd { margin: 0; font-size: .875rem; color: var(--text-secondary); line-height: 1.5; }
.card-example { font-size: .8125rem; color: var(--muted); margin: .65rem 0 0; padding-top: .65rem; border-top: 1px solid var(--border-subtle); }
.highlight-box {
  padding: var(--space-4) var(--space-5); border-radius: var(--radius-lg);
  background: var(--accent-soft); border: 1px solid color-mix(in srgb, var(--accent) 25%, var(--border));
  margin-bottom: var(--space-4);
}
.highlight-box p { margin: 0; color: var(--text); font-size: .9375rem; }
.proposal-section { margin-bottom: var(--space-6); }
.biz-grid { display: grid; gap: .65rem; margin: var(--space-4) 0; }
@media (min-width: 640px) { .biz-grid { grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); } }

/* Module cards */
.module-card {
  padding: var(--space-5); border: 1px solid var(--border); border-radius: var(--radius-lg);
  background: var(--surface); margin-bottom: var(--space-4);
}
.module-code {
  display: inline-block; font-size: .6875rem; font-weight: 650; letter-spacing: .04em;
  text-transform: uppercase; color: var(--accent); margin-bottom: .35rem;
}
.module-card h3 { margin: 0 0 .35rem; font-size: 1.0625rem; font-weight: 650; letter-spacing: -.02em; }
.module-lead { margin: 0 0 var(--space-4); color: var(--text-secondary); font-size: .875rem; }

/* Pricing */
.pricing-dashboard { margin-bottom: var(--space-6); }
.pricing-hero-stats {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: .65rem; margin-bottom: var(--space-5);
}
.ph-stat {
  padding: var(--space-4); border-radius: var(--radius-lg); border: 1px solid var(--border);
  background: var(--surface);
}
.ph-stat.primary { border-color: color-mix(in srgb, var(--accent) 35%, var(--border)); background: var(--accent-soft); }
.ph-label { display: block; font-size: .6875rem; font-weight: 550; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); margin-bottom: .35rem; }
.ph-value { display: block; font-size: 1.375rem; font-weight: 700; color: var(--accent); line-height: 1.2; letter-spacing: -.02em; }
.ph-formula { display: block; font-size: .75rem; color: var(--muted); margin-top: .35rem; }
.pricing-card {
  margin-bottom: var(--space-5); padding: var(--space-5); border-radius: var(--radius-lg);
  background: var(--surface); border: 1px solid var(--border);
}
.pricing-card.highlight-card { border-left: 3px solid var(--accent); }
.pricing-card.secondary-card { background: var(--bg-subtle); }
.pricing-card h3 { margin: 0 0 .35rem; font-size: .9375rem; font-weight: 650; }
.pricing-card-lead { margin: 0 0 var(--space-4); color: var(--muted); font-size: .8125rem; }
.pricing-note { margin: .65rem 0 0; font-size: .8125rem; color: var(--muted); }
.pricing-quick-ref {
  padding: var(--space-4); border-radius: var(--radius-lg); background: var(--bg-subtle);
  border: 1px solid var(--border);
}
.pricing-quick-ref h3 { margin: 0 0 .65rem; font-size: .8125rem; font-weight: 650; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); }
.pricing-quick-ref ul { margin: 0; padding-left: 1.1rem; font-size: .875rem; color: var(--text-secondary); }
.pricing-subtable { margin: 0; padding: 0; background: transparent; }

/* Tables */
.table-wrap { overflow-x: auto; margin: var(--space-3) 0; border: 1px solid var(--border); border-radius: var(--radius); }
table, .data-table, .pricing-table, .mini-table { width: 100%; border-collapse: collapse; font-size: .8125rem; }
.data-table, .pricing-table, .mini-table, table { background: var(--surface); }
th, td { border-bottom: 1px solid var(--border-subtle); padding: .55rem .75rem; text-align: left; vertical-align: top; }
thead th { background: var(--bg-subtle); font-weight: 600; font-size: .75rem; text-transform: uppercase; letter-spacing: .03em; color: var(--muted); border-bottom: 1px solid var(--border); }
tbody tr:last-child td { border-bottom: none; }
tbody tr:hover { background: var(--bg-subtle); }
.pricing-table .total-row { font-weight: 650; background: var(--bg-subtle); }
.pricing-table .num, .data-table .num { text-align: right; white-space: nowrap; font-variant-numeric: tabular-nums; }
.pricing-table .money, .pricing-table .money-col { text-align: right; font-weight: 600; color: var(--accent); }
.pricing-table .note-col { font-size: .8125rem; color: var(--muted); }
td br { display: block; margin-bottom: .3rem; }
td ul { margin: .2rem 0 .2rem 1rem; padding: 0; }
code { font-size: .85em; background: var(--bg-subtle); padding: .12rem .35rem; border-radius: 4px; font-family: ui-monospace, monospace; }

/* Investment / cost blocks */
.investment-overview {
  margin: var(--space-4) 0; padding: var(--space-5);
  background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-lg);
}
.investment-lead { margin: 0 0 var(--space-4); font-size: .9375rem; line-height: 1.6; color: var(--text-secondary); }
.investment-stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: .65rem; margin-bottom: var(--space-4); }
.inv-stat { padding: .85rem; border-radius: var(--radius); border: 1px solid var(--border); background: var(--bg-subtle); text-align: center; }
.inv-stat.highlight { border-color: color-mix(in srgb, var(--accent) 35%, var(--border)); background: var(--accent-soft); }
.inv-n { display: block; font-size: 1.25rem; font-weight: 700; color: var(--accent); }
.inv-l { display: block; font-size: .8125rem; margin-top: .25rem; color: var(--text-secondary); }
.inv-hint, .inv-hint-block { display: block; font-size: .75rem; color: var(--muted); margin-top: .2rem; }
.investment-split { display: grid; grid-template-columns: 1fr 1fr; gap: .65rem; margin-bottom: var(--space-4); }
@media (max-width: 640px) { .investment-split { grid-template-columns: 1fr; } }
.split-col { padding: var(--space-4); border-radius: var(--radius); border: 1px solid var(--border); font-size: .875rem; }
.split-col.nsc, .split-col.vendor { border-left: 3px solid var(--accent); }
.split-col.winbook { border-left: 3px solid #0d9488; }
.split-col h4 { margin: 0 0 .65rem; font-size: .8125rem; font-weight: 650; }
.split-col ul { margin: 0; padding-left: 1.1rem; color: var(--text-secondary); }
.cost-stack-wrap { margin-bottom: var(--space-4); }
.cost-stack { display: flex; height: 2.75rem; border-radius: var(--radius); overflow: hidden; border: 1px solid var(--border); margin: .55rem 0; }
.stack-seg {
  flex: var(--w); min-width: 3rem; display: flex; align-items: center; justify-content: center;
  font-size: .625rem; text-align: center; padding: .2rem; line-height: 1.25; color: #fff; font-weight: 500;
}
.stack-seg.eng { background: var(--accent); }
.stack-seg.infra { background: #0891b2; }
.stack-seg.content { background: #059669; }
.stack-seg.mkt { background: #d97706; }
.stack-seg.buffer { background: #71717a; }
.stack-total { font-size: .8125rem; margin: 0; color: var(--text-secondary); }
.investment-mini { margin: 0 0 var(--space-4); padding: var(--space-4); background: var(--bg-subtle); border-radius: var(--radius-lg); border: 1px solid var(--border); }
.investment-mini h4 { margin: 0 0 .65rem; font-size: .8125rem; font-weight: 650; }

/* Flow & timeline */
.flow-chart { border: 1px solid var(--border); border-radius: var(--radius-lg); padding: var(--space-4); margin: var(--space-3) 0; background: var(--surface); }
.flow-title { margin: 0 0 .75rem; font-size: .8125rem; font-weight: 650; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); }
.flow-step { padding: .65rem .85rem; background: var(--bg-subtle); border-radius: var(--radius); border: 1px solid var(--border-subtle); }
.flow-step strong { display: block; margin-bottom: .2rem; font-size: .875rem; color: var(--text); }
.flow-step span { font-size: .8125rem; color: var(--muted); }
.flow-arrow { text-align: center; color: var(--muted); font-size: .875rem; padding: .2rem; }
.timeline-bar { display: flex; height: 3.25rem; border-radius: var(--radius); overflow: hidden; border: 1px solid var(--border); margin: var(--space-3) 0; }
.tl-phase { flex: var(--w); background: var(--accent); color: #fff; display: flex; flex-direction: column; justify-content: center; align-items: center; padding: .2rem; font-size: .6875rem; text-align: center; min-width: 2.5rem; font-weight: 500; }
.tl-phase:nth-child(2) { background: #6366f1; }
.tl-phase:nth-child(3) { background: #8b5cf6; }
.tl-phase:nth-child(4) { background: #059669; }
.flow-desc { font-size: .8125rem; color: var(--muted); margin: .35rem 0 0; }

/* Architecture & diagrams */
.arch-diagram { display: flex; flex-direction: column; gap: .65rem; margin: var(--space-3) 0; }
.arch-row { display: flex; flex-wrap: wrap; align-items: center; gap: .45rem; }
.arch-box { padding: .5rem .85rem; background: var(--bg-subtle); border: 1px solid var(--border); border-radius: var(--radius); font-size: .8125rem; }
.arch-box.user { border-color: var(--accent); }
.arch-box.app { background: #ecfdf5; }
[data-theme="dark"] .arch-box.app { background: #14532d; }
.arch-box.cdn { background: #fffbeb; }
[data-theme="dark"] .arch-box.cdn { background: #713f12; }
.mermaid-wrap { margin: var(--space-4) 0; padding: var(--space-4); background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-lg); overflow-x: auto; }
.mermaid-wrap pre.mermaid { margin: 0; padding: 0; background: transparent; border: none; font-size: .8125rem; white-space: pre-wrap; }
pre.code-block { margin: var(--space-4) 0; padding: var(--space-4); background: var(--bg-subtle); border: 1px solid var(--border); border-radius: var(--radius); overflow-x: auto; font-size: .8125rem; }

/* Infrastructure stages */
.stage-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: .65rem; margin: var(--space-4) 0; }
.stage-card { padding: var(--space-4); border-radius: var(--radius-lg); border: 1px solid var(--border); background: var(--surface); border-top: 3px solid var(--accent); }
.stage-card h4 { margin: 0 0 .35rem; font-size: .875rem; font-weight: 650; }
.stage-ccu { font-weight: 650; margin: .25rem 0; color: var(--accent); font-size: .875rem; }
.stage-tag { font-size: .8125rem; color: var(--muted); margin: 0 0 .35rem; }
.stage-cost { font-size: .8125rem; margin: .55rem 0 0; color: var(--muted); }

/* FAQ & glossary */
.glossary-dl dt { font-weight: 650; font-size: .875rem; margin-top: var(--space-4); color: var(--text); }
.glossary-dl dt:first-child { margin-top: 0; }
.glossary-dl dd { margin: .2rem 0 0; color: var(--text-secondary); font-size: .875rem; line-height: 1.55; }
.faq-item { margin-bottom: var(--space-4); padding-bottom: var(--space-4); border-bottom: 1px solid var(--border-subtle); }
.faq-item:last-child { border-bottom: none; margin-bottom: 0; padding-bottom: 0; }
.faq-item h4 { margin: 0 0 .35rem; font-size: .9375rem; font-weight: 600; color: var(--text); }
.faq-item p { margin: 0; color: var(--text-secondary); font-size: .875rem; line-height: 1.55; }

/* Source details & file content */
.source-details { margin: var(--space-4) 0; border: 1px solid var(--border); border-radius: var(--radius); overflow: hidden; }
.source-details summary { cursor: pointer; font-weight: 600; font-size: .8125rem; padding: .65rem .85rem; background: var(--bg-subtle); color: var(--text-secondary); }
.source-details .table-wrap { border: none; border-radius: 0; margin: 0; }
.file-content { color: var(--text-secondary); }
.section-body { margin-bottom: var(--space-3); }
.roadmap-table-wrap { overflow-x: auto; margin: var(--space-3) 0; }
.roadmap-table { font-size: .8125rem; min-width: 640px; }
.roadmap-table .stage-cell { vertical-align: top; font-weight: 600; background: var(--bg-subtle); min-width: 10rem; }

@media (max-width: 900px) {
  .sidebar { transform: translateX(-100%); }
  .sidebar.open { transform: translateX(0); box-shadow: var(--shadow-lg); }
  .menu-toggle { display: block; }
}
"""

MERMAID_BOOT = """
<script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
<script>
(function () {
  function initMermaid() {
    if (!window.mermaid) return;
    const dark = document.documentElement.getAttribute('data-theme') === 'dark';
    mermaid.initialize({
      startOnLoad: false,
      theme: dark ? 'dark' : 'neutral',
      securityLevel: 'loose',
      flowchart: { useMaxWidth: true, htmlLabels: true },
    });
    document.querySelectorAll('.mermaid-wrap pre.mermaid').forEach((el) => {
      if (el.getAttribute('data-processed')) return;
      el.removeAttribute('data-processed');
    });
    mermaid.run({ querySelector: '.mermaid-wrap pre.mermaid' }).catch(function () {});
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initMermaid);
  } else {
    initMermaid();
  }
})();
</script>
"""


def main():
    write_report()
    module_titles = {r[0]: r[1] for r in _MODULES_RAW}
    views_html = build_ia_views()

    html_doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Winbook — Implementation Proposal</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>{CSS}{IA_LAYOUT_CSS}</style>
</head>
<body>
<div class="layout">
  <aside class="sidebar">
    {build_sidebar_header(
        total_weeks=TOTAL_WEEKS,
        weeks_dev=WEEKS_DEV,
        weeks_discovery=WEEKS_DISCOVERY,
        mvp_fn=MVP_FN_COMMITTED,
        esc=esc,
    )}
    <div id="sidebarNav">{build_ia_sidebar(module_titles, esc)}</div>
  </aside>
  <div class="main-shell">
    <div class="top-bar">
      <p class="top-bar-title" id="viewTitle">Tổng quan</p>
      <div class="top-bar-actions">
        <button type="button" class="btn btn-ghost" id="showTechNav">Technical</button>
        <button type="button" class="btn" id="themeToggle" aria-label="Toggle theme">Dark</button>
      </div>
    </div>
    <main class="main" id="top">
      {views_html}
      <footer class="site-footer">
        <p>Winbook MVP · Implementation Proposal</p>
      </footer>
    </main>
  </div>
</div>
{build_bottom_nav()}
<button type="button" class="btn btn-primary menu-toggle" id="menuToggle" aria-label="Open menu">Menu</button>
<script>{IA_JS}</script>
{MERMAID_BOOT}
</body>
</html>"""

    OUT.write_text(html_doc, encoding="utf-8")
    index = NSC_DIR / "index.html"
    index.write_text(html_doc, encoding="utf-8")
    print(f"Wrote {OUT} ({len(html_doc):,} bytes)")
    print(f"Wrote {index} (Netlify entry)")


if __name__ == "__main__":
    main()
