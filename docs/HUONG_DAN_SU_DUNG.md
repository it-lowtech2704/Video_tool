# 🎬 HƯỚNG DẪN VẬN HÀNH HỆ THỐNG VIDEO TỰ ĐỘNG (WITH LOVE FOR KIDS)

> **Chào bạn! Hệ thống đã được thiết lập hoàn chỉnh 100%. Bạn không cần phải đụng vào code hay dòng lệnh nữa.**

---

## 🌟 1. CÁC NÚT BẤM TIỆN LỢI NGOÀI MÀN HÌNH DESKTOP

Đã tạo sẵn **3 nút bấm 1-Click** ngay trên màn hình Desktop của bạn:

1. **`DASHBOARD VIDEO (Xem Tien Do)`**  
   👉 **Nhấp đúp chuột:** Mở ngay giao diện Dashboard trực quan để theo dõi tiến độ từng series, xem video, xem link YouTube và thumbnail mà không cần vào thư mục code.
2. **`CHAY VIDEO HOM NAY (1-Click)`**  
   👉 **Nhấp đúp chuột:** Tự động sản xuất và đăng tập tiếp theo ngay lập tức (dùng khi bạn muốn làm video ngay ban ngày mà không cần đợi đến 00h00 đêm).
3. **`HUY TAT MAY (1-Click)`**  
   👉 **Nhấp đúp chuột:** Hủy ngay lập tức lệnh tắt máy nếu bạn đang ngồi làm việc.

---

## ⏰ 2. CƠ CHẾ TỰ ĐỘNG HÀNG NGÀY (2 VIDEO / 1 NGÀY: 00H00 & 18H00 CHUẨN MỸ)

- **Lịch hẹn giờ:** Hàng ngày Windows Task Scheduler sẽ tự động đánh thức tác vụ chạy ngầm đúng **2 khung giờ vàng thị trường Mỹ**:
  - **Ca 1 (18:00 chiều VN):** Đúng **7:00 AM sáng tại Mỹ** — Đón các bé thức dậy ăn sáng & chuẩn bị đi nhà trẻ.
  - **Ca 2 (00:00 đêm VN):** Đúng **1:00 PM trưa tại Mỹ** — Đón các bé tan học về nhà và giải trí buổi chiều tối.
- **Quy trình tự động 100%:**
  1. Tự động chọn tập tiếp theo theo chu kỳ 7 chủ đề (Động vật ➔ Nghề nghiệp ➔ Chữ số ➔ Bảng chữ cái ➔ Phương tiện ➔ Màu sắc ➔ Trái cây).
  2. Tạo hoạt hình vui nhộn, chèn âm thanh giọng đọc chuẩn bản xứ Mỹ, hòa âm hiệu ứng SFX & nhạc nền BGM đa chủ đề.
  3. Đặt logo kênh ở **góc dưới bên phải** (không viền).
  4. Tạo ảnh bìa thumbnail 9:16 chất lượng cao.
  5. Đồng bộ toàn bộ file vào thư mục riêng theo từng chủ đề trên Google Drive (cấu hình trong `.env`).
  6. Tự động đăng video lên kênh YouTube dưới dạng **Shorts công khai** (Made for Kids).
  7. Tự động quét và dọn dẹp các video cũ trên máy (> 3 ngày) để giải phóng ổ cứng (Bảo đảm giữ nguyên vĩnh viễn trên Google Drive và YouTube).
  8. Gửi email báo cáo chi tiết kèm link YouTube mới về Gmail của bạn (cấu hình `EMAIL_RECEIVER` trong `.env`).
- **Nếu máy tính tắt nguồn tại thời điểm hẹn giờ:**  
  Tính năng `StartWhenAvailable` đã được kích hoạt. **Khi bạn vừa bật máy tính lên, hệ thống sẽ tự động chạy bù ngay lập tức!**
- **Cơ chế quản lý tắt máy thông minh:**  
  - **Ca đêm (00:00):** Hộp thoại đếm ngược 120 giây (2 phút) xuất hiện. Nếu bạn ngủ thì máy tự tắt để tiết kiệm điện. Nếu bạn đang ngồi máy, chỉ cần bấm nút `[🟢 HỦY TẮT MÁY (TÔI ĐANG DÙNG)]`.
  - **Ca chiều (18:00):** Hệ thống **tự động bỏ qua tắt máy** và giữ nguyên trạng thái máy tính để bạn tiếp tục làm việc bình thường!

---

## 🛡️ 3. CƠ CHẾ BẢO VỆ KHI RỚT MẠNG / MẤT KẾT NỐI INTERNET

Hệ thống đã được lập trình cơ chế phòng vệ nhiều lớp:

| Tình huống | Cách hệ thống xử lý tự động |
| :--- | :--- |
| **Mất mạng khi lưu Google Drive** | File được sao lưu vào ổ `G:\` (bộ nhớ đệm cục bộ của Google Drive Desktop). Khi có mạng trở lại, ứng dụng Google Drive trên máy sẽ tự động tải lên đám mây ngầm. |
| **Mất mạng khi đang tải lên YouTube** | Bộ tải lên sẽ **tự động thử lại 10 lần** với cơ chế phục hồi byte (Resumable Upload). Khi mạng chập chờn có lại, video sẽ tiếp tục tải từ vị trí bị ngắt quãng mà không cần bắt đầu lại từ đầu. |
| **Mất mạng hoàn toàn (suốt đêm)** | **Video KHÔNG BAO GIỜ BỊ MẤT!** Hệ thống sẽ lưu giữ file video an toàn trên ổ cứng và đánh dấu trạng thái `pending_upload`. Lần chạy tiếp theo (hoặc khi có mạng), hệ thống phát hiện video đã tạo sẵn và **tải bù lên YouTube ngay lập tức mà KHÔNG CẦN TỐN THỜI GIAN RENDER LẠI**! |
| **Xóa file sau 3 ngày** | Có chốt an toàn: **Chỉ xóa file trên máy tính khi video ĐÃ ĐĂNG LÊN YOUTUBE THÀNH CÔNG**. Nếu video chưa đăng (do rớt mạng), hệ thống **TUYỆT ĐỐI KHÔNG XÓA**. |

---

## 🎵 4. HỆ THỐNG ÂM THANH & HIỆU ỨNG SINH ĐỘNG (SFX & BGM)

Hệ thống được trang bị bộ hòa âm đa tầng chuẩn phòng thu cho thiếu nhi:

### A. Bộ Hiệu ứng Âm thanh Hoạt hình (SFX)
- **`pop.mp3`**: Tiếng bong bóng nổ vui tai khi nhân vật hoạt hình xuất hiện.
- **`boing.mp3`**: Tiếng lò xo nhảy tưng tưng khi nhân vật nhún nhảy trên màn hình.
- **`whoosh.mp3`**: Tiếng gió lướt êm ái khi đổi phân cảnh.
- **`ding.mp3` & `sparkle.mp3`**: Tiếng chuông ngân & bụi phép thuật lấp lánh khi bé nghe và phát âm từ vựng.
- **`tada.mp3`**: Tiếng kèn chiến thắng chúc mừng bé hoàn thành bài học ở cuối video.

### B. Bộ sưu tập Nhạc nền Phòng thu Đa chủ đề (Studio Thematic BGM)
Mỗi thể loại video được hòa âm bằng một bản nhạc phòng thu vui tươi, bản quyền CC-BY chất lượng cao (Kevin MacLeod / Wikimedia Commons), tự động né giọng đọc (ducking) xuống mức 14%:
1. **🐾 Động vật (`animals`):** *Monkeys Spinning Monkeys* — Vui nhộn, tinh nghịch, sảng khoái.
2. **🚗 Phương tiện (`vehicles`):** *Meatball Parade* — Nhịp điệu kèn đồng rộn rã, tưng bừng.
3. **🔢 Chữ số (`numbers`):** *Fluffing a Duck* — Hài hước, nảy tưng bừng theo từng nhịp đếm.
4. **🔤 Chữ cái (`alphabet`):** *Carefree* — Ukulele và huýt sáo ngập tràn ánh nắng.
5. **🎨 Màu sắc (`colors`):** *Carefree* — Trong trẻo, ấm áp cho thế giới sắc màu.
6. **🍎 Trái cây (`fruits`):** *Blue Feather* — Acoustic guitar êm dịu, ngọt ngào.
7. **👷 Nghề nghiệp (`occupations`):** *Scheming Weasel* — Hóm hỉnh, bước chân rộn ràng cho các ngành nghề.

---

## 🎨 5. CÔNG NGHỆ CHUYỂN ĐỘNG & BỐ CỤC ĐẾM SỐ ĐỘT PHÁ

1. **Remotion Spring Motion Engine (`core/motion_engine.py`):**
   - Thẻ nhân vật 3D, thanh tiến trình xem video (Retention Bar) và huy hiệu đỉnh nảy đàn hồi theo phương trình vật lý vi phân (Spring: mass=1.0, stiffness=125, damping=12), chuyển động mềm mại tự nhiên.
2. **Counting Layout Engine 1..10 (`core/animator.py`):**
   - **Chuẩn hóa sư phạm:** Khi đến chủ đề đếm số, màn hình tự động hiển thị chính xác $N$ vật thể tương ứng (Số 7 = 7 con bướm, Số 8 = 8 quả cherry, Số 9 = 9 chiếc bánh, Số 10 = 10 chú bọ rùa).
   - Đính kèm huy hiệu số tròn cam ① đến ⑩ và nảy lần lượt (staggered spring pop-in) giúp bé dễ dàng chỉ tay đếm theo.
3. **Chuẩn hóa phát thanh EBU R128 (-16 LUFS):**
   - Đảm bảo âm lượng đầu ra đạt chuẩn phát thanh quốc tế, phát êm ái trên mọi thiết bị di động và TV.

---

## 🔧 6. THAY ĐỔI CẤU HÌNH (KHI CẦN THIẾT)

Tất cả cấu hình bảo mật được quản lý tập trung trong file [.env](file:///.env):
- **Đổi email nhận báo cáo & cảnh báo:** Mở file `.env` và sửa dòng `EMAIL_RECEIVER=dia_chi_mail_moi@gmail.com`.
- **Cấu hình mật khẩu ứng dụng Gmail:** Sửa `EMAIL_SENDER` và `EMAIL_APP_PASSWORD` trong `.env`.
- **Đổi kênh YouTube:** Mở PowerShell gõ `python -m tools_admin.auth_youtube` để đăng nhập kênh mới bằng trình duyệt.
