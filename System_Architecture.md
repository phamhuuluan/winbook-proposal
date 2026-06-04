## System Architecture

Phase 1

Thi thử • E-Commerce • CRM

## Architecture Design Document

Version 1.0

## 26/05/2026

1. Tổng quan kiến trúc

Tài liệu này mô tả kiến trúc tổng thể của hệ thống Phase 1, bao gồm cách bố trí các tầng (tier), công nghệ sử dụng tại từng tầng, và vai trò của từng thành phần.

Nguyên tắc thiết kế:

- Modular Monolith: Tách module rõ ràng theo DDD, dễ mở rộng thành microservices sau này

- API-first: Backend cung cấp REST API chuẩn, FE và mobile dùng chung

- Cloud-native trên BizFly: Tận dụng managed services, latency thấp cho user VN

- Stateless application: Mọi state lưu Valkey/PostgreSQL, app server scale ngang được

- Event-driven ready: Outbox pattern từ đầu, sẵn sàng mở rộng async processing

1.1. Tổng quan các tầng

2. Sơ đồ kiến trúc tổng thể

Sơ đồ dưới đây thể hiện toàn bộ hệ thống Phase 1, từ user đến database, bao gồm cả các dịch vụ bên ngoài.

Hình 1: Kiến trúc tổng thể Phase 1

3. Mô tả chi tiết từng tầng

3.1. Client tier

Tầng client là nơi người dùng và các hệ thống bên ngoài tương tác với hệ thống. Có 3 nhóm client chính:

End user browser

Người dùng cuối truy cập qua trình duyệt web (Chrome, Safari, Edge, Firefox) trên cả desktop và mobile. Đây là kênh chính để học viên xem khóa học, mua sách, làm bài thi.

- Đối tượng: Học sinh, sinh viên, người đi làm, khách mua hàng

- Thiết bị: Desktop, laptop, mobile browser (chiếm 60-70% traffic EdTech VN)

- Yêu cầu: Hỗ trợ trình duyệt mới (last 2 versions), mobile-first design

Admin browser

Đội ngũ quản trị nội bộ truy cập admin panel để quản lý nội dung, đơn hàng, học viên, và xem báo cáo.

- Đối tượng: Admin hệ thống, quản lý nội dung, giáo viên, kế toán, support

- Quyền truy cập: Phân quyền theo role (RBAC), mỗi role có dashboard riêng

- Yêu cầu bảo mật: 2FA bắt buộc, có thể giới hạn IP, audit log đầy đủ

3rd-party callback

Các dịch vụ bên ngoài gọi vào hệ thống qua webhook để thông báo sự kiện (thanh toán thành công, delivery status...).

- Đối tượng: VNPay IPN, MoMo IPN, các provider third-party

- Đặc điểm: Server-to-server call, không có user agent

- Yêu cầu: Verify signature, idempotency, IP whitelist từ provider

3.2. Edge tier - Cloudflare

Tầng edge là điểm tiếp xúc đầu tiên giữa client và hệ thống. Cloudflare đứng trước mọi traffic, xử lý các tác vụ cơ bản trước khi forward về server gốc.

Vai trò chính: Là lớp bảo vệ đầu tiên, tăng tốc tải trang nhờ CDN cache, giảm tải cho server gốc.

Các chức năng cụ thể

- CDN cache: Static asset (CSS, JS, image, font) được cache tại edge gần user, giảm latency từ 200ms (qua Singapore) xuống 30ms (edge HN/HCM)

- SSL termination: Quản lý HTTPS certificate tự động (Let's Encrypt + Cloudflare cert), wildcard cho subdomain

- WAF (Web Application Firewall): Lọc các request độc hại - SQL injection, XSS, bot attack

- DDoS protection: Hứng các cuộc tấn công DDoS dưới 1Tbps mặc định, không tốn phí

- Rate limit: Giới hạn request/giây theo IP hoặc user, chống brute force và scraping

- Page rules: 3 rules miễn phí - cache aggressive cho static, bypass cache cho API, force HTTPS

Lý do chọn Cloudflare

- Free tier mạnh nhất thị trường: Unlimited bandwidth, SSL, DDoS protection - $0/tháng

- Edge location tại Việt Nam: Có POP tại Hà Nội và TP.HCM, latency cực thấp cho user VN

- Setup đơn giản: Đổi nameserver domain sang Cloudflare là xong, không cần code

- Mature và stable: Phục vụ ~20% web traffic toàn cầu, được nhiều startup VN dùng

3.3. Frontend tier

Tầng frontend gồm 2 ứng dụng web riêng biệt: E-Commerce App cho người dùng cuối và Admin App cho quản trị. Cả 2 deploy trên BizFly Cloud Server, sử dụng chung Backend API.

E-Commerce App (Next.js 15)

Ứng dụng storefront chính, nơi người dùng xem khóa học, mua sách, làm bài thi. Yêu cầu SEO cao và performance tốt.

- Framework: Next.js 15 với App Router, kết hợp Server Components và Client Components

- Render mode: SSR cho trang động, ISR cho trang sản phẩm/khóa học (cache + revalidate), SSG cho trang tĩnh

- SEO: Metadata API built-in, Open Graph, structured data dễ triển khai

- Optimization: next/image tự resize, lazy-load, convert WebP/AVIF

- Route handlers: Xử lý logic nhạy cảm server-side (checkout, webhook), không expose secret

Admin App (Angular 19)

Ứng dụng quản trị nội bộ với nhiều form, table, dashboard phức tạp. Không cần SEO, ưu tiên enterprise features.

- Framework: Angular 19 với Standalone Components, Signals reactive

- UI Library: Angular Material 3 - Table, Form, Dialog, Chart sẵn enterprise-grade

- Routing: Guard mạnh (CanActivate, CanDeactivate, Resolve) cho phân quyền nhiều role

- DI mạnh: Dependency Injection built-in giúp quản lý service, testing dễ

- LTS stable: Chu kỳ LTS 3 năm, ít breaking changes ảnh hưởng production

Stack chung cho cả 2 app

- TypeScript 5+: Type safety đầy đủ, giảm bug runtime

- Tailwind CSS: Utility-first, mobile-first design, đồng bộ design system

- TanStack Query (EC): Cache, background refetch, optimistic updates

- Zustand (EC) / Signals (Admin): State management nhẹ, không boilerplate

3.4. API Gateway tier

Tầng gateway nằm giữa frontend và backend application, đóng vai trò "cảnh sát giao thông" - định tuyến request, xác thực, và bảo vệ backend khỏi traffic không hợp lệ.

Thành phần

- BizFly Load Balancer: Phân tải giữa nhiều instance Spring Boot khi scale ngang, health check tự động, fail-over khi 1 instance chết

- Nginx reverse proxy: Cấu hình routing chi tiết, compression, request/response buffering

Chức năng

- Routing: Phân định route - /api/* về Spring Boot, /admin/* về Admin app, /* về EC app

- JWT validation: Validate token tại edge trước khi đến app, giảm tải cho BE - chỉ request hợp lệ mới được forward

- Health check: Mỗi 10s ping endpoint /actuator/health, tự động remove instance chết khỏi pool

- Rate limiting (lớp 2): Bổ sung cho Cloudflare, giới hạn theo user logged-in

- Request logging: Log mọi request với correlation ID, dễ debug khi có lỗi

3.5. Application tier - Spring Boot 4 Modular Monolith

Đây là tầng business logic chính, viết bằng Java 21 + Spring Boot 4, theo kiến trúc Modular Monolith với 7 bounded context rõ ràng theo Domain-Driven Design.

Lý do chọn Modular Monolith: Đơn giản triển khai, phát triển nhanh hơn microservices 2-3x ở giai đoạn đầu, vẫn giữ tính tách biệt module để dễ mở rộng thành microservices sau này khi thực sự cần.

Các module trong hệ thống

Pattern và best practices

- Outbox Pattern: Mọi state change quan trọng ghi vào bảng outbox_event cùng transaction, publisher đẩy ra queue async

- Idempotency: Mọi API tạo/sửa support idempotency-key header, đặc biệt cho payment

- Repository pattern: DB access qua repository, dễ migrate sau này

- Soft delete: Dùng deleted_at thay vì xóa thật, cho phép recover

- Audit log: Mọi thay đổi quan trọng log: who, when, what, before, after

- UUID v7: Primary key time-ordered, dễ shard sau, không lộ thông tin business

3.6. Data tier - BizFly Cloud

Tầng dữ liệu gồm 3 thành phần chính, mỗi cái phục vụ một loại workload khác nhau.

PostgreSQL 16 (BizFly Cloud Database)

Database chính của hệ thống, lưu mọi dữ liệu relational quan trọng.

- Managed service: BizFly lo backup, patching, monitoring, fail-over

- Cấu hình: Primary + 1 read replica từ Phase 1 (separation of write/read)

- Backup: Daily snapshot, point-in-time recovery 7 ngày

- Đặc tính dùng: JSONB cho exam schema linh hoạt, full-text search built-in, MVCC mạnh cho concurrent transactions

Valkey 8 (self-host trên Cloud Server)

Cache distributed, queue đơn giản, session store. Self-host trên BizFly Server để tiết kiệm chi phí giai đoạn đầu.

- Use case: Session JWT refresh, cache course list, rate limiting, distributed lock cho payment, queue notification

- Capacity: Single node cache.medium đủ cho 100K MAU, sau scale lên cluster

- Persistence: AOF + RDB snapshot, backup hàng ngày

- Lý do dùng Valkey thay Redis: BSD license thực sự open, không bị lock-in về license như Redis sau 2024

BizFly Simple Storage (Object Storage)

Lưu file upload và static asset không serve trực tiếp từ app server.

- S3-compatible API: Dùng được mọi SDK chuẩn S3 (AWS SDK, MinIO client)

- Use case: Avatar, ảnh khóa học, attachment, certificate PDF, backup file

- Bảo mật: Bucket private mặc định, dùng signed URL cho file protected

3.7. External services

Các dịch vụ bên ngoài tích hợp với hệ thống. Mỗi dịch vụ có abstraction layer trong BE để dễ thay đổi provider sau này.

VNPay Gateway

- Vai trò: Cổng thanh toán universal, cover 95% user VN

- Methods: Thẻ ATM nội địa (40+ ngân hàng), Visa/Master/JCB, QR Code

- Flow: Redirect user sang trang VNPay, return về sau khi thanh toán, IPN server-to-server

MoMo Gateway

- Vai trò: Bắt nhóm user trẻ ưa pay nhanh bằng ví MoMo (60% user VN có cài)

- Methods: Ví MoMo (1-2 chạm), thẻ ATM, QR Code

- Conversion: Cao hơn VNPay 15-20% cho nhóm trẻ

BizFly Email

- Vai trò: Transactional email - welcome, password reset, order confirmation, receipt

- Tích hợp: SMTP hoặc REST API, có template engine

eSMS / Zalo OA

- eSMS: SMS OTP cho login/đăng ký, alert quan trọng - $0.02-0.05 per SMS

- Zalo OA: Push notification miễn phí cho user follow OA - tận dụng tối đa cho EdTech VN

- Strategy: Ưu tiên Zalo OA (free), fallback SMS khi user chưa follow

4. Ví dụ data flow

Phần này mô tả 3 luồng dữ liệu điển hình để thấy cách các tầng phối hợp với nhau.

4.1. Luồng đăng nhập

- User nhập email/password trên Next.js E-Commerce → POST /api/auth/login

- Cloudflare lọc bot, rate limit, forward đến BizFly LB

- BizFly LB phân tải đến 1 instance Spring Boot

- Auth module verify password (BCrypt), tạo JWT access token + refresh token

- Refresh token lưu Valkey với TTL 30 ngày

- Return access token (15 phút) và refresh token cho client

- Next.js lưu access token vào httpOnly cookie

4.2. Luồng mua khóa học

- User chọn khóa học, bấm "Thanh toán" trên Next.js

- FE gọi POST /api/orders với idempotency-key

- E-Commerce module tạo order trạng thái PENDING, lưu PostgreSQL

- Payment module tạo payment_transaction, gọi VNPay/MoMo API để lấy URL

- Return URL về FE → redirect user sang gateway

- User trả tiền tại gateway, gateway redirect về /payment/return + gửi IPN về /payment/ipn

- IPN handler verify signature, update status SUCCESS, ghi outbox_event

- Event publisher đẩy event "PaymentSucceeded" ra Valkey queue

- Notification consumer pick event, gửi email confirm qua BizFly Email

- CRM consumer pick event, update segment user

4.3. Luồng làm bài thi

- Student vào trang /exam/{id}, FE gọi GET /api/exams/{id}

- Exam module check quyền, load questions từ PostgreSQL (cache hit qua Valkey nếu có)

- FE render questions, student làm bài

- Mỗi answer submit → POST /api/exams/{id}/answer (async)

- Scoring engine so sánh answer với correct answer, lưu vào exam_attempt

- Khi student submit cuối, tính tổng điểm, lưu kết quả, trả về real-time

- Outbox event "ExamCompleted" → CRM update tracking học tập

5. Ghi chú về scaling

Kiến trúc này được thiết kế để scale từ MVP (5K MAU) đến quy mô lớn (1M+ MAU) mà không cần refactor toàn bộ.

5.1. Scale ngang

- Application tier: Spring Boot stateless, tăng số instance qua BizFly Auto Scaling Group

- Database: Thêm read replica khi read-heavy, vertical scale instance khi write-heavy

- Cache: Valkey cluster mode khi vượt 100K MAU, 3 shards mỗi shard 1 replica

- Static asset: Cloudflare CDN scale tự động, không giới hạn

5.2. Scale tính năng

- Tách Video service: Khi thêm video player, tách module riêng tích hợp Bunny Stream

- Tách AI service: Python FastAPI riêng cho RAG chatbot, gợi ý khóa học

- Tách Livestream service: WebFlux + AWS IVS cho realtime

- Tách MXH service: Feed, follow, comment khi cần social features

Trigger để tách microservice: Module có team riêng >4 dev, cần scale khác biệt, release cycle khác, hoặc monolith deploy >15 phút. Thường rơi vào khoảng 300K-500K MAU.
