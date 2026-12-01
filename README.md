# KinShield — Khiên Gia Đình

> **Dự án tham gia giải MoMo TechDay 2026** — Chủ đề **Anti-Scam**: *Nhận diện và cảnh báo lừa đảo trước khi mất tiền hoặc thông tin.*

🌐 **Website:** [https://www.kinshield.click](https://www.kinshield.click)

---

## Giới thiệu dự án

**KinShield (Khiên Gia Đình)** là ứng dụng bảo vệ gia đình trên điện thoại (**Android & iOS**), giúp cha mẹ và người lớn tuổi nhận diện, phòng tránh các kịch bản lừa đảo trực tuyến tại Việt Nam trước khi mất tiền hoặc lộ thông tin nhạy cảm, đồng thời kết nối con cái từ xa mà vẫn tôn trọng tối đa sự riêng tư.

---

## 3 Lớp Bảo Vệ Cốt Lõi

1. **Lớp 1 — Soi 1 chạm X-Ray:** Chia sẻ ảnh chụp Zalo, biên lai chuyển khoản, mã VietQR hoặc đường link lạ sang ứng dụng để phát hiện ảnh chỉnh sửa số tiền (ELA), mã QR đánh tráo, tên miền giả mạo và tệp `.apk` độc hại.
2. **Lớp 2 — Can thiệp giọng nói tiếng Việt (Voice Guardian):** Phát hiện dấu hiệu thao túng tâm lý (cô lập, hù dọa, đòi đọc mã OTP) ngay trong cuộc gọi và cất tiếng Việt ấm áp qua loa điện thoại giúp cha mẹ bình tĩnh cúp máy.
3. **Lớp 3 — Hạ nhiệt 180 giây & Con đồng duyệt (Family Co-Sign):** Tạm đóng băng giao dịch lớn tới số tài khoản lạ và gửi thẻ cảnh báo (ẩn nội dung trò chuyện riêng) sang điện thoại con để bấm chặn từ xa; hết 180 giây nếu con bận, giao dịch tự động hủy an toàn.

---

## 4 Kịch Bản Lừa Đảo Phổ Biến Tại Việt Nam

- **Bill chuyển khoản giả & Quishing VietQR:** Soi vùng chỉnh sửa số tiền và bóc đúng số tài khoản thật từ mã QR.
- **DeepVoice / Giả giọng người thân báo tai nạn gấp:** Phát hiện kịch bản hối chuyển tiền khẩn cấp vào tài khoản lạ và nhắc gọi xác minh trực tiếp máy thật của con.
- **Shipper giả gọi hủy gói cước, đòi OTP:** Chặn liên kết mạo danh và nhắc tuyệt đối không đọc 6 số OTP.
- **Giả Công an / VNeID gửi tệp `.apk`:** Cảnh báo tệp cài đặt độc hại, cắt cơn hoảng loạn bằng giọng Việt và khóa giao dịch 180 giây.

---

## Hệ Sinh Thái Repository

Dự án **KinShield** được tổ chức theo kiến trúc tách dịch vụ gồm **6 repository**:

| Repository | Công nghệ | Vai trò |
| :--- | :--- | :--- |
| [**KinShield-Mobile**](https://github.com/MoMo-Techday/KinShield-Mobile) | React Native / Expo | Ứng dụng điện thoại Android & iOS (Chế độ Cha Mẹ & Chế độ Con) |
| [**KinShield-Web**](https://github.com/MoMo-Techday/KinShield-Web) | Next.js / Tailwind CSS | Trang giới thiệu sản phẩm & cổng tài khoản gia đình |
| [**KinShield-Core**](https://github.com/MoMo-Techday/KinShield-Core) | NestJS / PostgreSQL / Redis / Socket.IO | Backend lõi xác thực, ghép đôi gia đình & đồng duyệt thời gian thực |
| [**KinShield-AI**](https://github.com/MoMo-Techday/KinShield-AI) | Python / FastAPI / Claude / Qdrant | Động cơ AI & pháp y số (X-Ray ảnh/URL/QR, phân tích cuộc gọi, RAG, TTS tiếng Việt) |
| [**KinShield-LocalStack**](https://github.com/MoMo-Techday/KinShield-LocalStack) | Docker Compose | Hạ tầng phát triển local (PostgreSQL, Redis, MinIO S3) |
| [**KinShield-Benchmark**](https://github.com/MoMo-Techday/KinShield-Benchmark) | JSON / Python | Bộ mẫu kịch bản lừa đảo tiếng Việt & kiểm thử đối chứng |

---

## Bộ Kiểm Thử Đối Chứng 100 Kịch Bản Đa Phương Thức (Vietnamese Anti-Scam Benchmark)

Kho này cung cấp **100 mẫu kiểm thử thực tế tại Việt Nam** (`65` scam + `35` benign / hard-negative) chia thành **6 bộ test đa dạng**:

1. **`call_single` (18 ca):** Cuộc gọi lừa đảo kinh điển (Giả Công an, VKS, Shipper OTP, DeepVoice tai nạn, EVN, Ngân hàng, BHXH, CSGT, Bắt cóc, Viettel, Tuyển CTV) & cuộc gọi bình thường.
2. **`call_multiturn` (8 ca):** Cuộc gọi leo thang nhiều lượt có lịch sử hội thoại (`history`) — Công an dẫn dụ chậm, Romance/Sàn vàng, AnyDesk/Trợ năng, Giả chùa/công đức, Giả cháu mượn tiền, đối chứng cuộc gọi gia đình/ngân hàng thật.
3. **`call_adversarial` (6 ca):** Không dấu (lỗi STT), tách chữ (`O T P`), tiếng lóng miền Nam, nói tránh ("niêm phong nguồn tiền") và ca bẫy khó (con gọi nhắc bố mẹ cảnh giác lừa đảo, công an khu vực mời ra phường miễn phí).
4. **`xray_text_url` (34 ca):** Tin nhắn Zalo/SMS, link `.apk` giả VNeID/EVN/eTax, typosquatting MoMo/VCB/BIDV/TCB/MB/ZaloPay/VPBank, tin nhắn giả bạn mượn tiền, và 12 ca đối chứng khó (tên miền chính chủ `momo.vn`, `dichvucong.gov.vn`, `vietcombank.com.vn`, bài báo VnExpress cảnh báo lừa đảo).
5. **`xray_adversarial_qr` (20 ca):** Link rút gọn `bit.ly`, né từ khóa, trộn Anh–Việt, chuỗi VietQR EMVCo thật (sai CRC-16, giả Công an/Shipper/Thuế vs VietQR gia đình 500k an toàn) và ca đối chứng khó.
6. **`xray_image` (14 ảnh thật):** Hóa đơn chỉnh sửa số tiền ELA (kèm cả chế độ **chỉ gửi ảnh, không chữ**), biên lai thật không chỉnh sửa, 4 mã QR PNG và ảnh chụp màn hình Zalo/SMS.

### Cách chạy benchmark

```bash
# Chạy đầy đủ 100 ca lên server production KinShield-AI
python run_benchmark.py --concurrency 4

# Hoặc chạy lên server local
python run_benchmark.py --base-url http://localhost:8000 --concurrency 4
```

Kết quả chi tiết được xuất tự động ra [`index.html`](./index.html) (sẵn sàng mở trực tiếp hoặc bật GitHub Pages), [`BENCHMARK_REPORT.md`](./BENCHMARK_REPORT.md) và [`benchmark_results.json`](./benchmark_results.json).

---

## Giấy phép

Phát hành theo giấy phép [MIT License](./LICENSE).

---

*KinShield — Khiên Gia Đình • Dự án tham gia giải **MoMo TechDay 2026**.*
