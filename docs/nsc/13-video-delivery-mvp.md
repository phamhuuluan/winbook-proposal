# Rà soát Video Delivery — MVP First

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
| Hạ tầng tổng (gói proposal cũ) | $1,500 – $1,800 |
| Trong đó phần video chuyên biệt (Bunny Stream + transcode/CDN) | ~$150 – $400 |
| **6 tháng đầu (hạ tầng tổng)** | **$9,000 – $10,800** |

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
| Hạ tầng tổng MVP (app + DB + Cloudflare + email) | ~$1,145 – $1,320 (phần lõi) |
| Object storage video (~400 bài, pilot) | ~$25 – $60 |
| Egress / CDN video (theo lượt xem thực tế) | ~$30 – $120 (tổng phần video ~$55–$180/tháng) |
| **Hạ tầng tổng sau tối ưu** | **$1,200 – $1,500** |
| **Tiết kiệm 6 tháng (so với gói cũ)** | **~$1,800 – $1,800** |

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
- **Tiết kiệm** ước ~$1,800–$1,800 USD trên 6 tháng hạ tầng so với gói có Bunny Stream đầy đủ ở quy mô pilot.
- **Nâng cấp** streaming chuyên biệt khi số liệu vận hành hoặc yêu cầu BRD chứng minh cần thiết.

*Báo cáo sinh tự động từ `scripts/video_delivery_mvp.py`.*
