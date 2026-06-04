#!/usr/bin/env python3
"""MVP video delivery review — costs, report markdown, HTML section for explainer."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "docs" / "nsc" / "13-video-delivery-mvp.md"

# --- Chi phí hạ tầng (USD/tháng, tham chiếu pilot / soft launch) ---
# Legacy: giả định Bunny Stream + DRM web trong gói infra tổng
INFRA_LEGACY_MONTHLY_LOW = 1_500
INFRA_LEGACY_MONTHLY_HIGH = 1_800
VIDEO_LEGACY_PLATFORM_LOW = 150
VIDEO_LEGACY_PLATFORM_HIGH = 400

# MVP tối ưu: Bizfly Object Storage + API signed URL + CDN cơ bản (không nền tảng stream chuyên biệt)
INFRA_MVP_MONTHLY_LOW = 1_200
INFRA_MVP_MONTHLY_HIGH = 1_500
VIDEO_MVP_STORAGE_LOW = 25
VIDEO_MVP_STORAGE_HIGH = 60
VIDEO_MVP_EGRESS_LOW = 30
VIDEO_MVP_EGRESS_HIGH = 120

INFRA_MONTHS = 6


def infra_six_month(low: int, high: int) -> tuple[int, int]:
    return low * INFRA_MONTHS, high * INFRA_MONTHS


def generate_markdown_report() -> str:
    leg_lo, leg_hi = infra_six_month(INFRA_LEGACY_MONTHLY_LOW, INFRA_LEGACY_MONTHLY_HIGH)
    mvp_lo, mvp_hi = infra_six_month(INFRA_MVP_MONTHLY_LOW, INFRA_MVP_MONTHLY_HIGH)
    save_lo = leg_lo - mvp_lo
    save_hi = leg_hi - mvp_hi

    return f"""# Rà soát Video Delivery — MVP First

> Báo cáo đối chiếu giải pháp video trong proposal Winbook với nguyên tắc **MVP First**: đơn giản, chi phí thấp, vận hành dễ, chỉ triển khai thành phần thực sự cần thiết.
> Căn cứ BRD M07 VID: *«DRM hoặc cơ chế secure streaming tương đương»* — watermark động, kiểm soát quyền, chống truy cập trực tiếp file; **không** bắt buộc DRM enterprise (Widevine/FairPlay) trong MVP web.

---

## 1. Giải pháp hiện tại (trong proposal trước rà soát)

| Thành phần | Mô tả |
| --- | --- |
| Nền tảng video | Bunny Stream (upload, transcode, CDN video) |
| Player | Shaka Player + DRM web |
| Bảo vệ | Watermark, entitlement, DRM license |
| Hạ tầng tổng | Bizfly (app/DB) + Bunny + Cloudflare + email/monitoring |

**Giả định chi phí (ước lượng):**

| Hạng mục | USD/tháng |
| --- | --- |
| Hạ tầng tổng (gói proposal cũ) | ${INFRA_LEGACY_MONTHLY_LOW:,} – ${INFRA_LEGACY_MONTHLY_HIGH:,} |
| Trong đó phần video chuyên biệt (Bunny Stream + transcode/CDN) | ~${VIDEO_LEGACY_PLATFORM_LOW:,} – ${VIDEO_LEGACY_PLATFORM_HIGH:,} |
| **6 tháng đầu (hạ tầng tổng)** | **${leg_lo:,} – ${leg_hi:,}** |

**Đặc điểm:** Phù hợp khi cần adaptive streaming đa tầng, DRM license server sẵn có, và team quen vận hành Bunny. Với MVP (400 video, lưu lượng pilot), **có thể dư năng lực và phí cố định/phút xem** so với nhu cầu thực tế.

---

## 2. Giải pháp tối ưu cho MVP (đề xuất chốt)

### Phương án chọn: **Phương án 1 + 2** (Object Storage + CDN cơ bản)

| Bước | Cách làm |
| --- | --- |
| Lưu trữ | Video gốc trên **Bizfly Object Storage** (S3-compatible) |
| Chuẩn bị phát | Upload pipeline: 1 profile HLS (vd. 720p) qua ffmpeg/batch — **không** multi-bitrate platform |
| Phát trên web | API NestJS: xác thực session → kiểm tra entitlement khóa/bài → cấp **signed URL / token URL** TTL ngắn (5–15 phút) |
| Player | Video.js hoặc player HLS nhẹ; **không** embed URL MP4 cố định trong HTML |
| Kiểm soát truy cập | Bắt buộc đăng nhập; kiểm tra quyền M05/M11/M06; giới hạn thiết bị/phiên (M01); referrer/session validation trên CDN khi bật |
| Watermark | Lớp watermark động (user ID / email rút gọn) trên player — đáp ứng BRD |
| CDN | Cloudflare hoặc CDN Bizfly cho segment HLS — cache theo lưu lượng, không Bunny Stream |

**Không triển khai trong MVP (trừ khi CR/BRD bổ sung):**

- Bunny Stream / Mux / Cloudflare Stream chuyên biệt
- DRM Widevine / FairPlay / PlayReady cấp enterprise
- Transcoding nhiều tầng tự động (ABR 360p–1080p)
- HLS/DASH nâng cao với license server riêng

**Diễn đạt nghiệp vụ (HTML / proposal):**

> Hệ thống áp dụng các cơ chế kiểm soát truy cập nhằm hạn chế việc tải và chia sẻ video trái phép trong giai đoạn MVP — không cam kết chống sao chép tuyệt đối.

---

## 3. Chi phí sau tối ưu

| Hạng mục | USD/tháng |
| --- | --- |
| Hạ tầng tổng MVP (app + DB + Cloudflare + email) | ~${INFRA_MVP_MONTHLY_LOW - VIDEO_MVP_STORAGE_LOW - VIDEO_MVP_EGRESS_LOW:,} – ${INFRA_MVP_MONTHLY_HIGH - VIDEO_MVP_STORAGE_HIGH - VIDEO_MVP_EGRESS_HIGH:,} (phần lõi) |
| Object storage video (~400 bài, pilot) | ~${VIDEO_MVP_STORAGE_LOW:,} – ${VIDEO_MVP_STORAGE_HIGH:,} |
| Egress / CDN video (theo lượt xem thực tế) | ~${VIDEO_MVP_EGRESS_LOW:,} – ${VIDEO_MVP_EGRESS_HIGH:,} (tổng phần video ~${VIDEO_MVP_STORAGE_LOW + VIDEO_MVP_EGRESS_LOW:,}–${VIDEO_MVP_STORAGE_HIGH + VIDEO_MVP_EGRESS_HIGH:,}/tháng) |
| **Hạ tầng tổng sau tối ưu** | **${INFRA_MVP_MONTHLY_LOW:,} – ${INFRA_MVP_MONTHLY_HIGH:,}** |
| **Tiết kiệm 6 tháng (so với gói cũ)** | **~${save_lo:,} – ${save_hi:,}** |

*Số liệu mang tính khung tham chiếu; billing thực tế theo meter Bizfly/Cloudflare.*

---

## 4. So sánh ba phương án

| Tiêu chí | PA1: Storage + API signed URL | PA2: Storage + CDN cơ bản (**MVP**) | PA3: Streaming chuyên biệt (Bunny…) |
| --- | --- | --- | --- |
| Chi phí MVP | Thấp nhất | Thấp–trung bình | Trung bình–cao (phút xem + transcode) |
| Vận hành | Đơn giản (1 cloud VN) | Đơn giản + cache CDN | Thêm vendor, dashboard riêng |
| Bảo vệ MVP | Entitlement + TTL URL + auth | + CDN cache có kiểm soát | + DRM license (nếu bật) |
| ABR / đa thiết bị | Hạn chế (1 profile) | Hạn chế | Mạnh |
| Nâng cấp sau | Dễ chuyển sang PA3 | Dễ | — |

---

## 5. Rủi ro chấp nhận được (MVP)

| Rủi ro | Mức | Ghi chú |
| --- | --- | --- |
| User kỹ thuật vẫn ghi màn hình / capture stream | Chấp nhận | BRD không yêu cầu chống copy tuyệt đối |
| Link signed URL bị lộ trong TTL ngắn | Thấp–trung bình | TTL ngắn + bind session/user; không chia sẻ công khai |
| Trải nghiệm mạng yếu kém hơn ABR đa tầng | Trung bình | 1 profile 720p + buffer; đo metric trước khi nâng cấp |
| Egress tăng đột biến | Trung bình | Cảnh báo billing; chuyển PA3 khi có số liệu |
| Không bảo vệ offline / app native | Chấp nhận | M18 PAPP = Future |

---

## 6. Điều kiện nâng cấp lên streaming chuyên nghiệp

Chỉ đề xuất Bunny Stream (hoặc tương đương) khi **ít nhất một** điều kiện sau đúng:

1. **Quy mô:** Phút xem/tháng hoặc egress vượt ngưỡng đã thống nhất (vd. >5–10 TB/tháng) và chi phí PA1/2 cao hơn gói stream có transcode gộp.
2. **Trải nghiệm:** Tỷ lệ buffering/complaint cao trên mạng 3G/4G VN; cần ABR 3+ rendition.
3. **Nghiệp vụ:** BRD/CR yêu cầu DRM license (Widevine/FairPlay) cho web hoặc app native (M18).
4. **Vận hành:** Team content cần portal upload/transcode tích hợp, không đủ nhân lực vận hành ffmpeg pipeline.
5. **Địa lý:** Cần PoP CDN video đa vùng ngoài phạm vi Cloudflare/Bizfly hiện tại.

**Lộ trình nâng cấp:** Giữ API entitlement không đổi → chuyển nguồn phát sang Bunny (embed/library ID) → bật DRM/watermark platform khi có CR.

---

## 7. Tác động engineering MVP

| Hạng mục | Trước | Sau rà soát |
| --- | --- | --- |
| POC tuần 0 | DRM credential Bunny | POC **secure streaming**: play 1 bài + watermark + entitlement |
| Stack M07 | Bunny + Shaka DRM | Storage + signed URL + player HLS + watermark |
| Milestone W6 | «Video DRM demo» | «Video kiểm soát truy cập + demo thi» |
| BRD alignment | Đáp ứng «secure streaming tương đương» | Không giảm acceptance entitlement/watermark/progress |

---

## 8. Kết luận

- **Không** mặc định Bunny Stream / DRM enterprise cho MVP.
- **Ưu tiên** Object Storage (Bizfly) + API có xác thực + URL hết hạn + CDN cơ bản.
- **Tiết kiệm** ước ~${save_lo:,}–${save_hi:,} USD trên 6 tháng hạ tầng so với gói có Bunny Stream đầy đủ ở quy mô pilot.
- **Nâng cấp** streaming chuyên biệt khi số liệu vận hành hoặc yêu cầu BRD chứng minh cần thiết.

*Báo cáo sinh tự động từ `scripts/video_delivery_mvp.py`.*
"""


def build_video_delivery_html_section() -> str:
    leg_lo, leg_hi = infra_six_month(INFRA_LEGACY_MONTHLY_LOW, INFRA_LEGACY_MONTHLY_HIGH)
    mvp_lo, mvp_hi = infra_six_month(INFRA_MVP_MONTHLY_LOW, INFRA_MVP_MONTHLY_HIGH)
    save_lo, save_hi = leg_lo - mvp_lo, leg_hi - mvp_hi

    return f"""
<section id="video-delivery-mvp" class="doc-section highlight-section">
  <h2>Video &amp; phát bài giảng (M07) — hướng MVP</h2>
  <p class="lead">Giai đoạn MVP <strong>không mặc định</strong> nền tảng streaming chuyên biệt (Bunny Stream, DRM license enterprise, transcoding nhiều tầng).
  Ưu tiên lưu video trên cloud Việt Nam, phát qua website sau khi kiểm tra quyền — chi phí và vận hành gọn hơn.</p>

  <div class="plain-callout">
    <p><strong>Cam kết diễn đạt:</strong> Hệ thống áp dụng các cơ chế kiểm soát truy cập nhằm hạn chế việc tải và chia sẻ video trái phép trong giai đoạn MVP
    (đăng nhập bắt buộc, kiểm tra quyền khóa, link phát có thời hạn, watermark theo tài khoản).
    <em>Không</em> hứa chống sao chép tuyệt đối — đủ cho nội dung trả phí giai đoạn đầu theo BRD M07.</p>
  </div>

  <h3>Luồng phát video (đơn giản)</h3>
  <div class="flow-chart">
    <div class="flow-step"><strong>Học sinh</strong><span>Bấm xem bài trên web (đã đăng nhập).</span></div>
    <div class="flow-arrow" aria-hidden="true">↓</div>
    <div class="flow-step"><strong>Winbook API</strong><span>Kiểm tra session, quyền khóa/bài, thiết bị — cấp link phát có thời hạn.</span></div>
    <div class="flow-arrow" aria-hidden="true">↓</div>
    <div class="flow-step"><strong>Lưu trữ + CDN</strong><span>Video trên Object Storage (Bizfly); segment qua CDN cơ bản khi cần.</span></div>
    <div class="flow-arrow" aria-hidden="true">↓</div>
    <div class="flow-step"><strong>Player</strong><span>Phát HLS; watermark hiển thị mã người dùng; lưu % tiến độ học.</span></div>
  </div>

  <h3>So sánh chi phí hạ tầng (tham chiếu 6 tháng đầu)</h3>
  <div class="table-wrap">
    <table>
      <thead><tr><th>Kịch bản</th><th>USD/tháng</th><th>6 tháng</th><th>Ghi chú</th></tr></thead>
      <tbody>
        <tr><td>Trước rà soát (có Bunny Stream)</td><td class="num">${INFRA_LEGACY_MONTHLY_LOW:,} – ${INFRA_LEGACY_MONTHLY_HIGH:,}</td><td class="num">${leg_lo:,} – ${leg_hi:,}</td><td>Video platform ~${VIDEO_LEGACY_PLATFORM_LOW:,}–${VIDEO_LEGACY_PLATFORM_HIGH:,}/tháng</td></tr>
        <tr><td><strong>MVP tối ưu (đề xuất)</strong></td><td class="num"><strong>${INFRA_MVP_MONTHLY_LOW:,} – ${INFRA_MVP_MONTHLY_HIGH:,}</strong></td><td class="num"><strong>${mvp_lo:,} – ${mvp_hi:,}</strong></td><td>Storage + egress; không phí stream platform cố định</td></tr>
        <tr><td>Tiết kiệm ước tính</td><td class="num">~${INFRA_LEGACY_MONTHLY_LOW - INFRA_MVP_MONTHLY_HIGH:,}–${INFRA_LEGACY_MONTHLY_HIGH - INFRA_MVP_MONTHLY_LOW:,}/tháng</td><td class="num">~${save_lo:,} – ${save_hi:,}</td><td>Pilot / soft launch</td></tr>
      </tbody>
    </table>
  </div>

  <h3>Cơ chế kiểm soát (MVP)</h3>
  <ul class="concept-list">
    <li>Signed URL / token URL TTL ngắn — không chia sẻ link công khai lâu dài.</li>
    <li>Authentication &amp; entitlement (khóa đã mua / mã kích hoạt) trước khi phát.</li>
    <li>Giới hạn thiết bị &amp; phiên (M01) — hạn chế chia sẻ tài khoản.</li>
    <li>Watermark động trên player — đối chiếu khi phát hiện leak.</li>
    <li>Referrer / session validation trên CDN (bật khi triển khai CDN).</li>
  </ul>

  <h3>Khi nào nâng cấp streaming chuyên biệt?</h3>
  <p>Chỉ khi lượng xem/egress lớn, trải nghiệm mạng yếu cần adaptive đa tầng, hoặc BRD yêu cầu DRM license cho app/web nâng cao.
  API kiểm tra quyền giữ nguyên — chỉ thay lớp phát và CDN video.</p>
</section>
"""


def flow_cloud_mvp_html() -> str:
    return """
<div class="arch-diagram plain-arch" role="img" aria-label="Sơ đồ hạ tầng đơn giản">
  <div class="arch-row"><span class="arch-box user">Học sinh / phụ huynh / admin</span><span class="arch-arrow">→</span><span class="arch-box">Cloudflare — cổng vào an toàn</span></div>
  <div class="arch-row"><span class="arch-box app">Bizfly Cloud — website, database, video (Object Storage)</span><span class="arch-note">Dữ liệu tại Việt Nam; link phát có thời hạn qua API</span></div>
  <p class="arch-note">Hạ tầng <strong>không cố định một lần</strong>: bắt đầu nhỏ, tăng dần khi người dùng tăng; có thể bổ sung CDN/stream chuyên biệt sau khi có số liệu.</p>
</div>
"""


def write_report() -> Path:
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(generate_markdown_report(), encoding="utf-8")
    return REPORT_PATH


if __name__ == "__main__":
    p = write_report()
    print(f"Wrote {p}")
