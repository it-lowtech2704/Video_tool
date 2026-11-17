# QUY CHUẨN DỰ ÁN TOOL VIDEO CHO BÉ

## 1. QUY TẮC BỔ SUNG HÌNH ẢNH (3D PIXAR BUFFER):
- Mỗi khi người dùng yêu cầu: `"Bổ sung ảnh"`, `"Vẽ ảnh"`, `"Tạo ảnh"` hoặc kiểm tra kho ảnh:
  - Hệ thống AI PHẢI LUÔN quét trước tối thiểu **3 đến 4 video tiếp theo** trong vòng xoay giáo trình (`kids_series_tracker.json`).
  - Xác định toàn bộ các từ vựng còn thiếu ảnh 3D trong thư mục `assets/kids/`.
  - Tiến hành vẽ và lưu trữ đầy đủ các ảnh còn thiếu chuẩn phong cách hoạt hình 3D Pixar Disney dễ thương.
  - Luôn đảm bảo kho ảnh gối đầu sẵn sàng cho 3-4 tập kế tiếp để các ca sản xuất tự động lúc **18:00 và 00:00** của Windows Task Scheduler luôn chạy mượt mà 100%.

## 2. LỊCH TRÌNH TỰ ĐỘNG CỦA HỆ THỐNG:
- **18:00 & 00:00:** Chạy sản xuất video tự động qua Task `DailyKidsVideo_00h00` (có bật Chạy bù khi bật máy).
- **08:00 sáng:** Chạy Task `DailyKids_AssetHealthCheck` quét trước 4 tập. Nếu phát hiện thiếu ảnh 3D thì gửi Email cảnh báo về email quản trị viên (cấu hình qua `EMAIL_RECEIVER` trong `.env`) và hiện popup nhắc nhở người dùng mở IDE.

## 3. QUY TẮC QUẢN LÝ CODE VÀ VIDEO THỬ NGHIỆM (TEST & EXPERIMENTAL HYGIENE):
- **Phân loại Video test / Video mẫu:**
  - Mọi video sinh ra để test tính năng, kiểm thử hiệu ứng hoặc dựng bản mẫu (demo/showcase) KHÔNG ĐƯỢC để tràn lan ở thư mục gốc.
  - Phải luôn được gom gọn và lưu trữ vào đúng thư mục đầu ra riêng biệt:
    - Video mẫu / thử nghiệm nâng cao: `output/showcase_improved_video/` hoặc `test_lab/outputs/`.
    - Video kiểm thử ngắn hạn / temp: `scratch/` hoặc thư mục con tương ứng.
- **Quản lý Code mới thử nghiệm (Chưa qua kiểm duyệt):**
  - Mọi script Python hoặc code mới sinh ra để nghiên cứu, test tính năng mới (chưa qua kiểm duyệt chính thức đưa vào `core/`) PHẢI được đặt riêng trong thư mục thử nghiệm:
    - Script kiểm thử tính năng: `test_lab/`
    - Thử nghiệm dự án chuyên sâu / luồng sáng tạo mới: `scratch/experiments/<ten_chuyen_muc>/`
  - **Quy chuẩn đặt tên:** Tên file code phải **ngắn gọn, súc tích, phản ánh chính xác mục tiêu** (Ví dụ: `test_motion.py`, `render_stickman.py`, `check_tts.py`), tuyệt đối tránh đặt tên dài dòng khó gõ.
  - **Sẵn sàng khởi động khi cần:** Mỗi code thử nghiệm phải được viết độc lập, có khối `if __name__ == '__main__':` rõ ràng hoặc kèm file `.bat` ngắn gọn để người dùng có thể nhấp đúp hoặc chạy lệnh khởi động ngay lập tức khi cần kiểm tra.

## 4. QUY CHUẨN PHÂN TÁCH HAI CỖ MÁY ĐỘC LẬP (DUAL PIPELINE ARCHITECTURE):
- **Cỗ máy 1 (Kids English Series - Chạy tự động 24/7):**
  - Quản lý: `kids_series_manager.py`, dữ liệu kịch bản tại `data/kids_series_tracker.json`.
  - Khởi động: `CHAY_VIDEO_HOM_NAY.bat` (Task Scheduler 18:00 & 00:00).
  - Đầu ra: `output/series_animals/`, `series_vehicles/`, v.v.
- **Cỗ máy 2 (Stickman Smart Thinker - Video Tâm lý & Kỷ luật):**
  - Quản lý: `tools_stickman/stickman_manager.py`, dữ liệu kịch bản tại `data/stickman_topics.json`.
  - Khởi động: `CHAY_TAO_VIDEO_NGUOI_QUE.bat`.
  - Đầu ra: `output/series_stickman/`.
  - Tuyệt đối không can thiệp hay sửa đổi lẫn nhau để đảm bảo sự ổn định của hệ thống thiếu nhi.

## 5. QUY CHUẨN LƯU TRỮ DỮ LIỆU & KỊCH BẢN (DATA DIRECTORY):
- Toàn bộ các file dữ liệu, kịch bản, tracker và cấu hình xác thực PHẢI được lưu tập trung trong thư mục `data/`:
  - `data/kids_series_tracker.json`, `data/kids_series_tracker.js`, `data/kids_series_tracker.bak`
  - `data/stickman_topics.json`
  - `data/client_secrets.json`, `data/token.json`
- Tuyệt đối không để các file dữ liệu tràn lan ở thư mục gốc để đảm bảo tính gọn gàng và an toàn bảo mật.


