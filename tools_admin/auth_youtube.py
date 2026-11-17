# -*- coding: utf-8 -*-
"""
Script xác thực tài khoản Google / YouTube OAuth2
Tự động làm mới hoặc cấp mới file token.json
"""
import sys
import os
from pathlib import Path

# Đảm bảo mã hóa console utf-8
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
if str(WORKSPACE_DIR) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_DIR))
TOKEN_FILE = WORKSPACE_DIR / "data" / "token.json"
if not TOKEN_FILE.is_file() and (WORKSPACE_DIR / "token.json").is_file():
    TOKEN_FILE = WORKSPACE_DIR / "token.json"

CLIENT_SECRETS_FILE = WORKSPACE_DIR / "data" / "client_secrets.json"
if not CLIENT_SECRETS_FILE.is_file() and (WORKSPACE_DIR / "client_secrets.json").is_file():
    CLIENT_SECRETS_FILE = WORKSPACE_DIR / "client_secrets.json"

def main():
    print("=" * 65)
    print("      XÁC THỰC LẠI TÀI KHOẢN YOUTUBE (OAUTH 2.0 TOKEN)")
    print("=" * 65)

    if not CLIENT_SECRETS_FILE.exists():
        print(f"\n[❌] LỖI: Không tìm thấy file xác thực: {CLIENT_SECRETS_FILE.name}")
        print("Vui lòng tải file client_secrets.json từ Google Cloud đặt vào thư mục.")
        return

    # Xóa token cũ đã hết hạn nếu có
    if TOKEN_FILE.exists():
        try:
            TOKEN_FILE.unlink()
            print("  [✓] Đã dọn dẹp token cũ đã hết hạn.")
        except Exception as e:
            print(f"  [!] Lưu ý dọn dẹp token cũ: {e}")

    print("\n[+] Đang khởi tạo trình duyệt để xác thực...")
    print("[+] Vui lòng chọn tài khoản sở hữu kênh và nhấn 'Cho phép / Allow'...")
    print("=" * 65 + "\n")

    try:
        from core.uploader import YouTubeAutoUploader
        youtube = YouTubeAutoUploader.get_authenticated_service()

        if TOKEN_FILE.exists() and TOKEN_FILE.stat().st_size > 0:
            print("\n" + "=" * 65)
            print("  🎉 XÁC THỰC THÀNH CÔNG 100%!")
            print(f"  [✓] File '{TOKEN_FILE.name}' mới đã được tạo và kích hoạt.")
            print("=" * 65)
        else:
            print("\n[!] Cảnh báo: Quá trình xác thực chưa hoàn tất.")
    except Exception as e:
        print(f"\n[❌] LỖI TRONG QUÁ TRÌNH XÁC THỰC: {e}")

if __name__ == "__main__":
    main()
