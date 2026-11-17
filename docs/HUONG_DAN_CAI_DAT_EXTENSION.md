# HƯỚNG DẪN CÀI ĐẶT & SỬ DỤNG CHROME EXTENSION TẠO VIDEO TỰ ĐỘNG

Hệ thống gồm 2 phần:
1. **Local Server (FastAPI :8000)**: Chạy trên máy bạn, điều khiển trí tuệ nhân tạo (Gemini, Imagen 3, Edge-TTS) và render video chất lượng cao bằng GPU/FFmpeg.
2. **Chrome Extension (Side Panel)**: Giao diện tiện ích gắn trực tiếp trên trình duyệt Chrome.

---

## BƯỚC 1: KHỞI ĐỘNG LOCAL SERVER TRÊN MÁY TÍNH (1-CLICK)

1. Trong thư mục `d:\VIDEO\tool_video`, bạn chỉ cần click đúp vào file:
   👉 **`CHAY_EXTENSION_SERVER.bat`**
2. Màn hình terminal màu xanh ngọc sẽ hiện lên:
   ```text
   🚀 CHROME VIDEO AUTOMATION BRIDGE SERVER ĐANG KHỞI ĐỘNG...
   🌐 Địa chỉ: http://127.0.0.1:8000
   ```
   *(Bạn cứ để cửa sổ này chạy ngầm trong lúc làm việc trên trình duyệt)*.

---

## BƯỚC 2: CÀI ĐẶT EXTENSION VÀO TRÌNH DUYỆT CHROME (CHỈ MẤT 15 GIÂY)

1. Mở trình duyệt Google Chrome, truy cập vào đường dẫn:
   ```text
   chrome://extensions/
   ```
2. Gạt công tắc **"Chế độ dành cho nhà phát triển" (Developer Mode)** ở góc trên cùng bên phải sang **BẬT (ON)**.
3. Bấm vào nút **"Tải tiện ích đã giải nén" (Load unpacked)** ở góc trên bên trái.
4. Chọn đúng thư mục:
   ```text
   D:\VIDEO\tool_video\extension
   ```
5. Xong! Bạn sẽ thấy biểu tượng **AI Video Creator** xuất hiện trên thanh công cụ của Chrome.  
   *(Mẹo: Hãy bấm vào biểu tượng chiếc ghim 📌 để ghim Extension lên thanh công cụ cho tiện dùng).*

---

## BƯỚC 3: TRẢI NGHIỆM VÀ SỬ DỤNG

### Cách 1: Bôi đen văn bản trên trang bất kỳ (Nhanh nhất)
1. Khi đang đọc một bài báo, mẩu truyện, hoặc tin tức hay:
2. **Bôi đen đoạn văn** -> **Click chuột phải** -> Chọn: **`🎬 Tạo Video AI từ nội dung này`**.
3. Cửa sổ **Side Panel** bên phải màn hình sẽ tự động trượt ra và nạp sẵn đoạn văn của bạn.
4. Chọn tỉ lệ (**📱 9:16 Shorts** hoặc **🖥️ 16:9 Ngang**), chọn giọng đọc, rồi bấm **"✨ Phân Tích & Lên Kịch Bản"**.

### Cách 2: Mở Side Panel trực tiếp
1. Bấm vào icon Extension trên thanh công cụ để mở Side Panel.
2. Bạn có thể tự gõ chủ đề hoặc bấm nút **"📄 Lấy nhanh nội dung trang web hiện tại"**.
3. Bấm **"✨ Phân Tích & Lên Kịch Bản"**.

---

## BƯỚC 4: DUYỆT & XUẤT VIDEO (BÁN TỰ ĐỘNG)

1. **Xem kịch bản phân cảnh:**
   * AI đã tự chia nội dung thành các cảnh (Scene 1, Scene 2, Scene 3,...).
   * Bạn có thể sửa lời đọc (voiceover) hoặc prompt vẽ ảnh nếu muốn.
   * Có thể bấm nút **"🎨 Vẽ thử ảnh AI"** để ngắm trước ảnh do Imagen 3 vẽ cho từng cảnh.
2. **Bấm "🚀 BẮT ĐẦU DỰNG VIDEO (1-CLICK)":**
   * Hệ thống tự động vẽ ảnh, thu âm giọng đọc và ghép video.
   * Thanh tiến trình chạy từ `0% -> 100%`.
3. **Thưởng thức thành phẩm:**
   * Trình phát video hiện lên ngay trong Side Panel để bạn xem thử.
   * Bấm **"📂 Mở Thư Mục Chứa Video"** để xem file `.mp4` trong Windows Explorer và đăng lên YouTube / TikTok / Facebook!
