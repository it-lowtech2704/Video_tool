# -*- coding: utf-8 -*-
"""
KIỂM TRA CẤU HÌNH GEMINI API KEY (IMAGEN 3)
===========================================
Chạy script này để xác nhận máy tính của bạn đã sẵn sàng tự động vẽ ảnh 3D Pixar
khi không có IDE mở.
"""

import sys
from pathlib import Path

# Đảm bảo in tiếng Việt có dấu
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from core.image_generator import KidsImageAIEngine

def main():
    print("=" * 65)
    print("   KIỂM TRA CẤU HÌNH TỰ ĐỘNG TẠO ẢNH 3D PIXAR (GEMINI IMAGEN 3)")
    print("=" * 65)

    api_key = KidsImageAIEngine.get_api_key()
    if not api_key:
        print("\n❌ CHƯA CÓ GEMINI API KEY TRONG FILE .env HOẶC HỆ THỐNG!")
        print("👉 Hướng dẫn lấy key miễn phí trong 1 phút:")
        print("   1. Truy cập: https://aistudio.google.com/")
        print("   2. Đăng nhập bằng Gmail của bạn")
        print("   3. Bấm nút 'Get API key' ở góc trái -> bấm 'Create API key'")
        print("   4. Mở file .env tại: d:\\VIDEO\\tool_video\\.env")
        print("   5. Dán key vào dòng: GEMINI_API_KEY=AIzaSy...")
        print("   6. Lưu file và chạy lại script này!")
        print("=" * 65)
        return False

    masked = api_key[:6] + "..." + api_key[-4:] if len(api_key) > 10 else "***"
    print(f"\n[✓] Đã phát hiện GEMINI_API_KEY: {masked}")
    print("[...] Đang gửi lệnh thử nghiệm tạo 1 ảnh 'panda' 3D Pixar qua Imagen 3...")

    test_out = Path(__file__).resolve().parent / "output" / "test_gemini_panda.jpg"
    test_out.parent.mkdir(parents=True, exist_ok=True)

    ok = KidsImageAIEngine.generate_image(
        subject="baby panda holding bamboo",
        output_path=test_out,
        api_key=api_key
    )

    if ok and test_out.is_file():
        size_kb = test_out.stat().st_size / 1024
        print(f"\n🎉 THÀNH CÔNG RỰC RỠ! Đã tạo ảnh 3D Pixar: {test_out.name} ({size_kb:.1f} KB)")
        print(f"📁 Đường dẫn ảnh: {test_out}")
        print("👉 Hệ thống hoàn toàn sẵn sàng tự động vẽ ảnh mỗi ngày khi bật máy!")
        print("=" * 65)
        return True
    else:
        print("\n❌ GỌI API THẤT BẠI. Vui lòng kiểm tra lại Key hoặc đường truyền mạng.")
        print("=" * 65)
        return False

if __name__ == "__main__":
    main()
