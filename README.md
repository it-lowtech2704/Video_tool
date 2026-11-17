# 🎬 HỆ THỐNG TỰ ĐỘNG HÓA SẢN XUẤT VIDEO 24/7 (AUTOMATED VIDEO ENGINE)

> **Hệ thống sản xuất nội dung video tự động hóa hoàn toàn:** Tự động lên kịch bản, vẽ hình ảnh 3D hoạt họa, lồng tiếng chuẩn bản xứ, đồng bộ phụ đề chữ nảy theo giọng nói, hòa âm phòng thu EBU R128 và đăng tải lên YouTube Shorts hàng ngày.

---

## 🌟 1. KIẾN TRÚC HAI CỖ MÁY ĐỘC LẬP (DUAL PIPELINE ARCHITECTURE)

Hệ thống được thiết kế theo kiến trúc module hóa độc lập, vận hành song song hai luồng nội dung khác nhau:

```mermaid
graph TD
    subgraph Engine1 ["🧸 CỖ MÁY 1: KIDS ENGLISH SERIES"]
        KM[kids_series_manager.py] --> KB[kids_series_tracker.json]
        KM --> ME[Remotion Spring Motion Engine]
        KM --> CE[Counting Layout Engine 1..10]
        KM --> WA[Whisper Phonics Aligner]
        KM --> AM[Audio Manager & CC-BY BGM]
        KM --> CP[Composer & EBU R128 Norm]
        KM --> YT1[YouTube Shorts Uploader]
    end

    subgraph Engine2 ["🧠 CỖ MÁY 2: STICKMAN SMART THINKER"]
        SM[tools_stickman/stickman_manager.py] --> ST[data/stickman_topics.json]
        SM --> SE[Stickman Procedural Animator]
        SM --> YT2[Output Series Stickman]
    end

    subgraph Bridge ["🌐 CHROME EXTENSION BRIDGE"]
        FE[FastAPI Bridge: server_extension.py] --> EXT[Chrome Side Panel Extension]
    end
```

### 🔹 Cỗ máy 1: Kids English Series (Chạy tự động 24/7)
- **Tập tin điều phối:** `kids_series_manager.py` | Kịch bản & Tiến độ: `kids_series_tracker.json` (hoặc `data/kids_series_tracker.json`)
- **Tập tin khởi động nhanh:** `CHAY_VIDEO_HOM_NAY.bat` (kèm cờ `--scheduled` cho Task Scheduler)
- **Chu kỳ xoay vòng 10 bước:** Xe cộ (30%), Động vật (30%), Chữ số (20%), Nghề nghiệp (10%), Bảng chữ cái (10%).
- **Thư mục đầu ra:** `output/series_vehicles/`, `output/series_animals/`, `output/series_numbers/`, v.v.

### 🔹 Cỗ máy 2: Stickman Smart Thinker (Video Tâm lý & Kỷ luật)
- **Tập tin điều phối:** `tools_stickman/stickman_manager.py` | Kịch bản: `data/stickman_topics.json`
- **Tập tin khởi động nhanh:** `CHAY_TAO_VIDEO_NGUOI_QUE.bat`
- **Thư mục đầu ra:** `output/series_stickman/`
- Hoàn toàn độc lập, không can thiệp hay ảnh hưởng đến luồng video thiếu nhi.

---

## ⚡ 2. CÁC CÔNG NGHỆ & NÂNG CẤP ĐỘT PHÁ

1. **Remotion Spring Motion Engine (`core/motion_engine.py`):**
   - Ứng dụng phương trình vi phân dao động điều hòa giảm chấn (damped harmonic oscillator) lấy cảm hứng từ Remotion & Framer Motion.
   - Thẻ nhân vật 3D, thanh tiến trình (retention bar) và huy hiệu đỉnh nảy đàn hồi tự nhiên, xóa bỏ chuyển động tuyến tính khô cứng.
2. **Counting Layout Engine 1..10 (`core/animator.py`):**
   - **Xóa bỏ hạt sạn sư phạm:** Khi video đếm số (ví dụ: Số 7), hệ thống tự động phân bổ ma trận đối xứng hiển thị **đúng 7 vật thể** bên trong thẻ (thay vì chỉ vẽ 1 hình đơn điệu).
   - Đính kèm huy hiệu số tròn màu cam (① đến ⑩) và nảy tuần tự (staggered spring pop-in) theo nhịp đọc.
3. **Whisper Phonics Aligner CPU 0 Đồng (`core/whisper_aligner.py`):**
   - Chạy mô hình Whisper Tiny siêu nhẹ trên CPU, không tốn GPU hay phí API.
   - Tích hợp `initial_prompt` định hướng từ vựng kịch bản, triệt tiêu 100% hiện tượng ảo giác (hallucination) khi đánh vần từng chữ cái.
4. **Hòa âm chuẩn phát thanh quốc tế EBU R128 (`core/composer.py`):**
   - Tự động chuẩn hóa âm lượng theo chuẩn phát thanh `-16 LUFS` (True Peak `-1.5 dBFS`).
   - Âm thanh phát trên điện thoại di động và TV to rõ, trong trẻo, không bao giờ bị méo tiếng hoặc chói gắt.
5. **Thư viện nhạc phòng thu bản quyền CC-BY (`core/audio_manager.py`):**
   - Trọn bộ 7 bản nhạc nền phòng thu của nhạc sĩ Kevin MacLeod (Creative Commons Attribution): *Meatball Parade, Monkeys Spinning Monkeys, Fluffing a Duck, Carefree, Blue Feather, Scheming Weasel*.
   - Tự động né giọng (ducking) xuống mức 14% (-17 dB) khi giọng đọc cất lên.
6. **Bộ đệm kho ảnh 3D Pixar gối đầu (`kiem_tra_kho_anh.py`):**
   - Quét trước tối thiểu **3 đến 4 tập tiếp theo** lúc 08:00 sáng. Nếu thiếu ảnh, tự động gửi email cảnh báo và popup GUI để người dùng bổ sung trước giờ chiếu.

---

## 🛠️ 3. HƯỚNG DẪN CÀI ĐẶT MÔI TRƯỜNG (SETUP GUIDE A - Z)

### Bước 1: Yêu cầu hệ thống
- **Hệ điều hành:** Windows 10 hoặc Windows 11 (khuyến nghị).
- **Python:** Phiên bản Python 3.10 trở lên (khuyến nghị Python 3.11 – 3.14).
- **FFmpeg:** Cài đặt sẵn trên hệ thống hoặc thư viện `imageio-ffmpeg` đi kèm.
- **Git:** Đã cài đặt Git for Windows.

### Bước 2: Clone repository & Tạo môi trường ảo
```bash
git clone <URL_REPOSITORY_CUA_BAN>
cd tool_video

# Tạo môi trường ảo Python
python -m venv venv
venv\Scripts\activate
```

### Bước 3: Cài đặt các thư viện phụ thuộc
```bash
pip install -r requirements.txt
```

### Bước 4: Cấu hình biến môi trường
Sao chép file `.env.example` thành `.env` và điền thông tin môi trường của bạn:
```bash
copy .env.example .env
```
Nội dung file `.env` cơ bản:
```env
# AI API Key (Miễn phí 100% tại https://aistudio.google.com/)
GEMINI_API_KEY=your_gemini_api_key_here

# Cấu hình Email báo cáo & cảnh báo (SMTP Gmail)
EMAIL_ENABLED=true
EMAIL_SENDER=your_email@gmail.com
EMAIL_APP_PASSWORD=your_16_char_app_password_here
EMAIL_RECEIVER=your_email@gmail.com
EMAIL_SUBSCRIBERS=subscriber1@gmail.com,subscriber2@gmail.com
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=465

# Thư mục Google Drive Desktop (Tùy chọn)
GOOGLE_DRIVE_FOLDER=
```

### Bước 5: Cấu hình xác thực YouTube Data API v3 (Tùy chọn)
Để video tự động upload lên YouTube Shorts:
1. Tạo một dự án trên [Google Cloud Console](https://console.cloud.google.com/) và kích hoạt **YouTube Data API v3**.
2. Tải file xác thực OAuth Client ID về và đổi tên thành `client_secrets.json`, lưu vào thư mục `data/` (hoặc thư mục gốc).
3. Đăng nhập 1 lần bằng trình duyệt:
   ```bash
   python -m tools_admin.auth_youtube
   ```
   Hệ thống sẽ tạo ra file `token.json` lưu phiên xác thực an toàn.

---

## ⏰ 4. LỊCH TRÌNH TỰ ĐỘNG HÓA (WINDOWS TASK SCHEDULER)

Hệ thống được thiết kế để tự động vận hành 3 tác vụ ngầm hàng ngày:

| Khung giờ | Tác vụ | Lệnh thực thi | Mô tả |
| :---: | :--- | :--- | :--- |
| **08:00 Sáng** | `DailyKids_AssetHealthCheck` | `CHAY_KIEM_TRA_KHO_ANH_AUTO.bat` | Quét trước 4 tập gối đầu. Nếu thiếu ảnh 3D thì hiện popup và gửi email cảnh báo. |
| **18:00 Chiều** | `DailyKidsVideo_18h00` | `CHAY_VIDEO_HOM_NAY.bat --scheduled` | Ca 1 (7:00 AM giờ Mỹ). Xuất bản video, giữ nguyên máy tính để người dùng tiếp tục làm việc. |
| **00:00 Đêm** | `DailyKidsVideo_00h00` | `CHAY_VIDEO_HOM_NAY.bat --scheduled` | Ca 2 (1:00 PM giờ Mỹ). Xuất bản video, hiển thị đếm ngược 120s tự tắt máy tiết kiệm điện. |

> [!TIP]
> Cả 2 ca sản xuất đều được kích hoạt cờ **`StartWhenAvailable` (Chạy bù khi bật máy)**. Nếu máy tính tắt nguồn đúng giờ hẹn, ngay khi bạn bật máy lên hệ thống sẽ tự động sản xuất bù ngay lập tức!

---

## 🚀 5. HƯỚNG DẪN VẬN HÀNH THỦ CÔNG (1-CLICK)

Ngoài chế độ tự động, bạn có thể chủ động kích hoạt bất kỳ lúc nào bằng các file `.bat`:

- **`CHAY_VIDEO_HOM_NAY.bat`**: Nhấp đúp để sản xuất và đăng tập thiếu nhi kế tiếp ngay lập tức.
- **`CHAY_TAO_VIDEO_NGUOI_QUE.bat`**: Nhấp đúp để sản xuất 1 tập video người que tâm lý & tư duy.
- **`CHAY_KIEM_TRA_KHO_ANH_AUTO.bat`**: Kiểm tra tức thì kho ảnh 3D Pixar cho 4 tập tiếp theo.
- **`CHAY_EXTENSION_SERVER.bat`**: Khởi động FastAPI Bridge Server cho Chrome Side Panel.
- **`dashboard_kids_series.html`**: Mở trực tiếp trên trình duyệt để theo dõi tiến độ từng series, xem video, link YouTube và ảnh thumbnail.
- **`tools_admin/HUY_TAT_MAY.bat`**: Hủy đếm ngược tắt máy khẩn cấp nếu bạn đang làm việc ban đêm.

---

## 📁 6. QUY CHUẨN CẤU TRÚC THƯ MỤC

```text
tool_video/
├── assets/
│   └── kids/                  # 120+ hình ảnh 3D Pixar chất lượng cao
├── audio/
│   ├── bgm/                   # 7 bản nhạc nền phòng thu CC-BY Kevin MacLeod
│   └── sfx/                   # Hiệu ứng âm thanh chuẩn 44.1kHz (pop, boing, ding...)
├── core/                      # Các động cơ cốt lõi
│   ├── animator.py            # Động cơ hoạt họa, Spring physics & Counting engine
│   ├── audio_manager.py       # Quản lý âm thanh, BGM & né giọng đọc (ducking)
│   ├── cleaner.py             # Dọn dẹp video cục bộ cũ sau 3 ngày
│   ├── composer.py            # Ghép video MoviePy & chuẩn hóa âm lượng EBU R128
│   ├── motion_engine.py       # Phương trình vi phân dao động đàn hồi Remotion
│   ├── researcher.py          # Bộ máy giáo trình vô tận (Infinite Curriculum)
│   ├── seo.py                 # Bộ máy SEO YouTube Shorts tự động
│   └── whisper_aligner.py     # Bóc tách mốc thời gian phụ đề Whisper CPU
├── data/                      # Thư mục dữ liệu & cấu hình bảo mật
│   ├── kids_series_tracker.json  # Cơ sở dữ liệu tiến độ và vòng xoay giáo trình
│   ├── client_secrets.json       # (Bảo mật) OAuth2 Client ID
│   └── token.json                # (Bảo mật) YouTube API Session Token
├── docs/                      # Tài liệu hướng dẫn chuyên sâu
├── output/                    # Thư mục chứa video thành phẩm (được .gitignore bảo vệ)
├── tools_admin/               # Bộ công cụ quản trị & cài đặt Task Scheduler
├── tools_stickman/            # Cỗ máy độc lập: Video Người Que Tư Duy
├── CHAY_VIDEO_HOM_NAY.bat     # Khởi động ca sản xuất thiếu nhi
├── kiem_tra_kho_anh.py        # Quét kiểm tra kho ảnh 3D
├── requirements.txt           # Danh mục thư viện Python
└── README.md                  # Hướng dẫn sử dụng & setup toàn diện
```

---

## 📄 7. BẢN QUYỀN & GIẤY PHÉP

- **Mã nguồn:** Bản quyền nội bộ dự án `tool_video`.
- **Âm nhạc (BGM):** Bản quyền Creative Commons Attribution (CC-BY 3.0 / 4.0) từ Kevin MacLeod (incompetech.com) & Wikimedia Commons.
- **Giọng đọc:** Microsoft Cognitive Services Neural TTS (`en-US-AnaNeural`).
