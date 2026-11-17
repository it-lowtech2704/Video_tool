# -*- coding: utf-8 -*-
"""
YOUTUBE AUTO-UPLOADER ENGINE: Hands-Free YouTube Shorts Publishing
==================================================================
Tự động xác thực OAuth2 và đăng tải video lên kênh YouTube cá nhân
kèm tiêu đề, mô tả chuẩn SEO, danh sách thẻ và gắn cờ 'Made for Kids'.
"""

import os
import json
import time
import socket
from pathlib import Path
from typing import Dict, Any, Optional

# Ưu tiên kết nối IPv4 để tránh nghẽn DNS IPv6 trên Windows
_orig_getaddrinfo = socket.getaddrinfo
def _ipv4_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)
socket.getaddrinfo = _ipv4_getaddrinfo

import google.oauth2.credentials
import google_auth_oauthlib.flow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError
from google.auth.transport.requests import Request

# Scopes cần thiết để quản lý và đăng video YouTube
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube"]
ROOT_P = Path(__file__).resolve().parent.parent
CLIENT_SECRETS_FILE = ROOT_P / "data" / "client_secrets.json"
if not CLIENT_SECRETS_FILE.is_file() and (ROOT_P / "client_secrets.json").is_file():
    CLIENT_SECRETS_FILE = ROOT_P / "client_secrets.json"

TOKEN_FILE = ROOT_P / "data" / "token.json"
if not TOKEN_FILE.is_file() and (ROOT_P / "token.json").is_file():
    TOKEN_FILE = ROOT_P / "token.json"


class YouTubeAutoUploader:
    """Module tự động đăng video Shorts lên kênh YouTube."""

    @classmethod
    def get_authenticated_service(cls):
        """Khởi tạo phiên dịch vụ YouTube API với OAuth2 tự động làm mới token."""
        creds = None
        if TOKEN_FILE.exists():
            try:
                creds = google.oauth2.credentials.Credentials.from_authorized_user_file(
                    str(TOKEN_FILE), SCOPES
                )
            except Exception as e:
                print(f"  [!] Lỗi đọc token cũ: {e}")
                creds = None

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                    with open(TOKEN_FILE, "w", encoding="utf-8") as token_f:
                        token_f.write(creds.to_json())
                    print("  [OK] Da tu dong lam moi phien dang nhap YouTube (Token Refreshed)!")
                except Exception as e:
                    print(f"  [!] Loi lam moi token: {e}")
                    creds = None

            if not creds:
                if not CLIENT_SECRETS_FILE.exists():
                    raise FileNotFoundError(
                        f"Chua tim thay file '{CLIENT_SECRETS_FILE.name}'! "
                        f"Vui long tai file xac thuc tu Google Cloud Console dat vao: {CLIENT_SECRETS_FILE}"
                    )

                flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
                    str(CLIENT_SECRETS_FILE), SCOPES
                )
                creds = flow.run_local_server(port=0)
                with open(TOKEN_FILE, "w", encoding="utf-8") as token_f:
                    token_f.write(creds.to_json())
                print(f"  [OK] Xac thuc thanh cong! Da luu thong tin phien vao: {TOKEN_FILE.name}")

        return build("youtube", "v3", credentials=creds)

    @classmethod
    def upload_video(
        cls,
        video_path: Path,
        title: str,
        description: str,
        tags: Optional[str] = None,
        privacy_status: str = "public",
        made_for_kids: bool = False
    ) -> Dict[str, Any]:
        """Tải video lên kênh YouTube với chế độ tối ưu luồng đề xuất Shorts Feed (Family & Education)."""
        if not video_path.exists():
            raise FileNotFoundError(f"Khong tim thay file video: {video_path}")

        print(f"\n[+] Dang chuan bi tai video len YouTube: {video_path.name}")
        print(f"  - Tieu de: {title}")
        print(f"  - Che do hien thi: {privacy_status.upper()}")
        print(f"  - Che do Shorts Feed: {'Danh rieng cho tre em (Made for Kids)' if made_for_kids else 'Toan quyen de xuat Shorts Feed (Family / ESL / Phonics)'}")

        youtube = cls.get_authenticated_service()

        tags_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []

        body = {
            "snippet": {
                "title": title[:100],  # YouTube giới hạn 100 ký tự cho tiêu đề
                "description": description[:5000],
                "tags": tags_list[:30],
                "categoryId": "27"  # 27 = Education (Giáo dục)
            },
            "status": {
                "privacyStatus": privacy_status,
                "selfDeclaredMadeForKids": made_for_kids
            }
        }

        # Chia nhỏ gói tin 2MB để truyền tải ổn định
        media = MediaFileUpload(
            str(video_path),
            mimetype="video/mp4",
            chunksize=2 * 1024 * 1024,
            resumable=True
        )

        request = youtube.videos().insert(
            part="snippet,status",
            body=body,
            media_body=media
        )

        response = None
        retry_count = 0
        max_retries = 10
        while response is None:
            try:
                status, response = request.next_chunk()
                if status:
                    progress = int(status.progress() * 100)
                    print(f"  [>] Dang tai len YouTube: {progress}%...")
                    retry_count = 0  # Reset counter khi có tiến trình thành công
            except HttpError as e:
                if e.resp.status in [500, 502, 503, 504]:
                    retry_count += 1
                    if retry_count > max_retries:
                        print(f"  [!] Da thu {max_retries} lan nhung may chu YouTube van ban.")
                        raise e
                    sleep_time = min(60, retry_count * 5)
                    print(f"  [!] May chu YouTube ban (5xx), dang thu lai lan {retry_count}/{max_retries} sau {sleep_time}s...")
                    time.sleep(sleep_time)
                else:
                    raise e
            except Exception as e:
                # Bắt các lỗi rớt mạng: Disconnection, Socket timeout, WinError 10054, DNS fail...
                retry_count += 1
                if retry_count > max_retries:
                    print(f"  [!] Mat ket noi mang qua lau ({max_retries} lan thu lai that bai).")
                    raise e
                sleep_time = min(60, retry_count * 5)
                print(f"  [!] Mat ket noi mang tam thoi ({type(e).__name__}). Dang tu dong ket noi lai lan {retry_count}/{max_retries} sau {sleep_time}s...")
                time.sleep(sleep_time)

        video_id = response.get("id")
        video_url = f"https://www.youtube.com/shorts/{video_id}"
        print(f"\n[+] DA TU DONG DANG THANH CONG LEN YOUTUBE!")
        print(f"  Link Video: {video_url}")
        return {
            "id": video_id,
            "url": video_url,
            "status": response.get("status", {}),
            "uploaded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ")
        }

    @classmethod
    def delete_video(cls, video_id: str) -> bool:
        """Xóa video khỏi kênh YouTube theo ID."""
        try:
            service = cls.get_authenticated_service()
            service.videos().delete(id=video_id).execute()
            print(f"  [OK] Da xoa video cu tren YouTube: {video_id}")
            return True
        except Exception as e:
            print(f"  [!] Loi khi xoa video {video_id} tren YouTube: {e}")
            return False



if __name__ == "__main__":
    import sys
    print("=" * 70)
    print("   XAC THUC VA KIEM TRA KET NOI KENH YOUTUBE")
    print("=" * 70)
    try:
        service = YouTubeAutoUploader.get_authenticated_service()
        channels_response = service.channels().list(mine=True, part="snippet").execute()
        items = channels_response.get("items", [])
        if items:
            ch_title = items[0]["snippet"]["title"]
            print(f"\n[+] KET NOI THANH CONG VOI KENH: '{ch_title}'!")
            print("[+] Tu nay he thong co the tu dong tai video len kenh cua ban.")
        else:
            print("\n[!] Da dang nhap nhung khong tim thay thong tin kenh.")
    except Exception as e:
        print(f"\n[!] Loi ket noi: {e}")
