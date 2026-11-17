# -*- coding: utf-8 -*-
"""
EMAIL NOTIFIER ENGINE: Daily Video Production & Distribution Report
===================================================================
Tự động gửi email báo cáo chi tiết (HTML email chuẩn responsive)
ngay sau khi mỗi tập video được sản xuất, đồng bộ Drive hoặc tải lên YouTube.
"""

import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from pathlib import Path
from typing import Dict, Any, Optional

try:
    from dotenv import load_dotenv
    _env_file = Path(__file__).resolve().parent.parent / ".env"
    if _env_file.is_file():
        load_dotenv(_env_file)
except Exception:
    pass


class EmailNotifier:
    """Gửi email báo cáo tiến độ và sản phẩm hàng ngày."""

    @classmethod
    def resolve_email_config(cls, email_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Ưu tiên lấy cấu hình email từ biến môi trường (.env), sau đó mới fallback về tracker.
        Đảm bảo an toàn bảo mật 100% khi Open Source mã nguồn lên Git.
        """
        cfg = dict(email_config or {})

        # 1. Trạng thái bật/tắt gửi email
        env_enabled = os.getenv("EMAIL_ENABLED")
        if env_enabled is not None:
            cfg["enabled"] = env_enabled.strip().lower() in ("true", "1", "yes", "on")
        elif "enabled" not in cfg:
            cfg["enabled"] = False

        # 2. Thông tin tài khoản người gửi & mật khẩu ứng dụng (App Password)
        cfg["sender_email"] = (os.getenv("EMAIL_SENDER") or cfg.get("sender_email") or "").strip()
        cfg["app_password"] = (os.getenv("EMAIL_APP_PASSWORD") or cfg.get("app_password") or "").strip()

        # 3. Email người nhận chính (mặc định lấy sender nếu không có)
        cfg["receiver_email"] = (os.getenv("EMAIL_RECEIVER") or cfg.get("receiver_email") or cfg["sender_email"]).strip()

        # 4. Danh sách người nhận video mới (Subscribers)
        env_subs = os.getenv("EMAIL_SUBSCRIBERS")
        if env_subs:
            cfg["video_subscribers"] = [s.strip() for s in env_subs.split(",") if s.strip()]
        elif "video_subscribers" not in cfg or not cfg["video_subscribers"]:
            cfg["video_subscribers"] = [cfg["receiver_email"]] if cfg["receiver_email"] else []

        # 5. Cấu hình máy chủ SMTP
        cfg["smtp_server"] = (os.getenv("SMTP_SERVER") or cfg.get("smtp_server") or "smtp.gmail.com").strip()
        try:
            cfg["smtp_port"] = int(os.getenv("SMTP_PORT") or cfg.get("smtp_port") or 465)
        except Exception:
            cfg["smtp_port"] = 465

        return cfg

    @classmethod
    def send_production_report(
        cls,
        email_config: Dict[str, Any],
        series_name: str,
        episode_num: int,
        episode_title: str,
        words: list,
        video_filename: str,
        seo_data: Dict[str, str],
        gdrive_synced: bool = False,
        youtube_url: Optional[str] = None,
        thumbnail_path: Optional[Path] = None,
        next_episode_info: Optional[str] = None,
        cleanup_info: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Gửi email báo cáo HTML đẹp mắt kèm thumbnail xem trước."""
        email_config = cls.resolve_email_config(email_config)
        if not email_config or not email_config.get("enabled", False):
            return False

        sender_email = email_config.get("sender_email")
        app_password = email_config.get("app_password")

        # Hỗ trợ danh sách người nhận thông báo video mới (chỉ nhận khi có video mới)
        raw_subscribers = email_config.get("video_subscribers")
        if raw_subscribers and isinstance(raw_subscribers, list):
            recipients = [str(s).strip() for s in raw_subscribers if str(s).strip()]
        elif raw_subscribers and isinstance(raw_subscribers, str):
            recipients = [s.strip() for s in raw_subscribers.split(",") if s.strip()]
        else:
            recipients = [email_config.get("receiver_email", sender_email)]

        # Lọc trùng lặp
        recipients = list(dict.fromkeys([r for r in recipients if r]))

        smtp_server = email_config.get("smtp_server", "smtp.gmail.com")
        smtp_port = int(email_config.get("smtp_port", 465))

        if not sender_email or not app_password or not recipients:
            print("  [!] Chưa cấu hình đầy đủ email/mật khẩu ứng dụng trong email_config.")
            return False

        from datetime import datetime
        cur_time = datetime.now().strftime("%H:%M")
        subject = f"🎉 [BÁO CÁO {cur_time}] Xuất bản thành công: {series_name} - Tập {episode_num}: {episode_title}"

        msg = MIMEMultipart("related")
        msg["Subject"] = subject
        msg["From"] = f"With Love for Kids <{sender_email}>"
        msg["To"] = ", ".join(recipients)

        words_html = "".join([
            f'<span style="display:inline-block; background:#EFF6FF; color:#1D4ED8; font-weight:bold; '
            f'padding:6px 14px; margin:4px; border-radius:20px; border:1px solid #BFDBFE;">{w.upper()}</span>'
            for w in words
        ])

        # Chuẩn hóa link YouTube sang chuẩn Shorts và Web
        import re
        video_id = None
        shorts_url = None
        watch_url = None
        if youtube_url:
            m = re.search(r'(?:v=|\/|youtu\.be\/|shorts\/)([0-9A-Za-z_-]{11})', str(youtube_url))
            if m:
                video_id = m.group(1)
                shorts_url = f"https://www.youtube.com/shorts/{video_id}"
                watch_url = f"https://www.youtube.com/watch?v={video_id}"
            else:
                shorts_url = str(youtube_url).strip()
                watch_url = str(youtube_url).strip()

        youtube_btn = ""
        if shorts_url:
            youtube_btn = f'''
            <div style="margin:25px 0 20px 0; text-align:center;">
                <!-- Nút chính mở YouTube Shorts trực tiếp -->
                <a href="{shorts_url}" target="_blank" rel="noopener noreferrer" 
                   style="background:#EF4444; color:#FFFFFF; text-decoration:none; 
                          padding:14px 28px; font-weight:bold; border-radius:30px; display:inline-block; font-size:16px;
                          box-shadow:0 4px 14px rgba(239, 68, 68, 0.35);">
                   ▶ XEM VIDEO TRÊN YOUTUBE SHORTS
                </a>

                <!-- Link dự phòng mở YouTube Web chuẩn (chống lỗi 404 khi ứng dụng shorts bị chặn) -->
                <div style="margin-top:10px;">
                    <a href="{watch_url}" target="_blank" rel="noopener noreferrer" 
                       style="color:#2563EB; font-size:13px; text-decoration:underline;">
                       🌐 Hoặc bấm vào đây để mở trên trình duyệt YouTube Web (Dự phòng)
                    </a>
                </div>

                <!-- Link thô hiển thị rõ ràng để người dùng có thể copy nếu trình duyệt chặn click -->
                <div style="margin-top:12px; padding:8px 14px; background:#F1F5F9; border:1px solid #E2E8F0; border-radius:8px; display:inline-block; max-width:90%;">
                    <span style="font-size:12px; color:#64748B;">Link trực tiếp: </span>
                    <a href="{shorts_url}" target="_blank" rel="noopener noreferrer" style="font-size:12px; color:#0F172A; font-weight:600; text-decoration:underline; word-break:break-all;">
                        {shorts_url}
                    </a>
                </div>
            </div>
            '''

        thumb_html = ""
        if thumbnail_path and thumbnail_path.exists():
            img_tag = '<img src="cid:thumbnail_img" alt="Bấm xem video" style="max-width:280px; width:100%; border-radius:12px; box-shadow:0 6px 18px rgba(0,0,0,0.12); display:block; margin:0 auto;" />'
            if shorts_url:
                thumb_html = f'''
                <div style="text-align:center; margin:20px 0;">
                    <p style="color:#64748B; font-size:13px; margin-bottom:8px;">ẢNH BÌA THUMBNAIL (Bấm vào ảnh để xem ngay):</p>
                    <a href="{shorts_url}" target="_blank" rel="noopener noreferrer" style="display:inline-block; text-decoration:none;">
                        {img_tag}
                    </a>
                </div>
                '''
            else:
                thumb_html = f'''
                <div style="text-align:center; margin:20px 0;">
                    <p style="color:#64748B; font-size:13px; margin-bottom:8px;">ẢNH BÌA THUMBNAIL (9:16):</p>
                    {img_tag}
                </div>
                '''

        cleanup_html = ""
        if cleanup_info and cleanup_info.get("cleaned_count", 0) > 0:
            cleanup_html = f'''
            <div style="background:#F0FDF4; border:1px solid #BBF7D0; border-radius:10px; padding:12px; margin-top:15px;">
                <p style="margin:0; font-size:13px; color:#166534;">
                    🧹 <b>Dọn dẹp dung lượng:</b> Đã tự động xóa {cleanup_info["cleaned_count"]} tập cũ (&gt;3 ngày) trên máy tính, giải phóng <b>{cleanup_info["freed_mb"]} MB</b>. Toàn bộ file vẫn được lưu trữ vĩnh viễn trên Google Drive!
                </p>
            </div>
            '''

        gdrive_notice = ""
        if gdrive_synced:
            gdrive_notice = '''
            <div style="margin-top:10px; font-size:13px; color:#0369A1;">
                ☁️ <b>Google Drive:</b> File video đã được đồng bộ • <a href="https://drive.google.com/drive/my-drive" target="_blank" rel="noopener noreferrer" style="color:#0284C7; font-weight:bold; text-decoration:underline;">Mở Google Drive Online ↗</a>
            </div>
            '''

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color:#F8FAFC; margin:0; padding:20px; color:#1E293B; }}
                .container {{ max-width:650px; margin:0 auto; background:#FFFFFF; border-radius:16px; overflow:hidden; border:1px solid #E2E8F0; box-shadow:0 4px 20px rgba(0,0,0,0.05); }}
                .header {{ background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%); color:#FFFFFF; padding:25px; text-align:center; }}
                .content {{ padding:25px; }}
                .card {{ background:#F1F5F9; border-radius:12px; padding:16px; margin-bottom:20px; }}
                .badge-success {{ background:#DCFCE7; color:#15803D; padding:4px 10px; border-radius:12px; font-weight:bold; font-size:12px; }}
                .table-row {{ display:flex; justify-content:space-between; padding:8px 0; border-bottom:1px solid #E2E8F0; }}
                .seo-box {{ background:#F8FAFC; border:1px solid #CBD5E1; border-radius:8px; padding:12px; font-family:monospace; font-size:12px; white-space:pre-wrap; max-height:180px; overflow-y:auto; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1 style="margin:0; font-size:22px;">🎬 BÁO CÁO SẢN XUẤT VIDEO TỰ ĐỘNG</h1>
                    <p style="margin:6px 0 0 0; opacity:0.9; font-size:14px;">Hệ thống vừa hoàn tất quy trình lúc {cur_time}</p>
                </div>
                
                <div class="content">
                    <div class="card">
                        <h2 style="margin:0 0 10px 0; font-size:18px; color:#1E293B;">
                            {series_name} - Tập {episode_num}: {episode_title}
                        </h2>
                        <div style="margin-bottom:8px;">
                            <span class="badge-success">✓ ĐÃ HOÀN TẤT</span>
                            {'<span class="badge-success" style="background:#DBEAFE; color:#1E40AF; margin-left:6px;">✓ ĐÃ ĐỒNG BỘ DRIVE</span>' if gdrive_synced else ''}
                            {'<span class="badge-success" style="background:#FEE2E2; color:#991B1B; margin-left:6px;">✓ ĐÃ LÊN YOUTUBE</span>' if shorts_url else ''}
                        </div>
                        <p style="margin:6px 0; font-size:14px; color:#475569;">
                            📁 <b>File video:</b> {video_filename}
                        </p>
                        {gdrive_notice}
                    </div>

                    <div style="margin-bottom:20px;">
                        <h3 style="font-size:15px; margin-bottom:8px; color:#334155;">📚 Từ vựng bài học hôm nay:</h3>
                        <div>{words_html}</div>
                    </div>

                    {thumb_html}
                    {youtube_btn}

                    <div style="margin-bottom:20px;">
                        <h3 style="font-size:15px; margin-bottom:8px; color:#334155;">📝 Tiêu đề & Mô tả YouTube Shorts (Sẵn sàng để copy):</h3>
                        <div class="seo-box"><b>TITLE:</b><br>{seo_data.get('title')}<br><br><b>DESCRIPTION:</b><br>{seo_data.get('description', '')[:300]}...</div>
                    </div>

                    {cleanup_html}

                    {f'''
                    <div style="background:#FEF3C7; border:1px solid #FDE68A; border-radius:10px; padding:12px; margin-top:15px;">
                        <p style="margin:0; font-size:13px; color:#92400E;">
                            ⏰ <b>Tập tiếp theo (Ca tự động kế tiếp):</b> {next_episode_info}
                        </p>
                    </div>
                    ''' if next_episode_info else ''}

                    <p style="text-align:center; color:#94A3B8; font-size:12px; margin-top:25px;">
                        Hệ thống tự động sản xuất video tiếng Anh thiếu nhi • Chạy ngầm Windows Task Scheduler
                    </p>
                </div>
            </div>
        </body>
        </html>
        """

        # Bản plain text chuẩn cho các ứng dụng email không bật HTML hoặc chống spam
        plain_text = f"""
BÁO CÁO SẢN XUẤT VIDEO TỰ ĐỘNG
==================================================
Chủ đề: {series_name} - Tập {episode_num}: {episode_title}
Từ vựng: {', '.join([str(w).upper() for w in words])}
File video: {video_filename}

▶ Xem YouTube Shorts: {shorts_url or 'Chưa tải lên'}
▶ Xem YouTube Web (Dự phòng): {watch_url or 'Chưa tải lên'}
☁️ Google Drive: https://drive.google.com/drive/my-drive

Tập tiếp theo: {next_episode_info or 'Theo lịch xoay vòng'}
==================================================
        """.strip()

        msg_alternative = MIMEMultipart("alternative")
        msg.attach(msg_alternative)
        msg_alternative.attach(MIMEText(plain_text, "plain", "utf-8"))
        msg_alternative.attach(MIMEText(html_content, "html", "utf-8"))

        # Đính kèm ảnh inline để hiện trực tiếp trong mail
        if thumbnail_path and thumbnail_path.exists():
            try:
                with open(thumbnail_path, "rb") as f_img:
                    mime_img = MIMEImage(f_img.read())
                    mime_img.add_header("Content-ID", "<thumbnail_img>")
                    mime_img.add_header("Content-Disposition", "inline", filename=thumbnail_path.name)
                    msg.attach(mime_img)
            except Exception as e:
                print(f"  [!] Lưu ý đính kèm ảnh mail: {e}")

        # Gửi qua SMTP
        try:
            recipients_str = ", ".join(recipients)
            print(f"\n[+] Dang gui email bao cao toi: {recipients_str}...")
            if smtp_port == 465:
                with smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=20) as server:
                    server.login(sender_email, app_password)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(smtp_server, smtp_port, timeout=20) as server:
                    server.starttls()
                    server.login(sender_email, app_password)
                    server.send_message(msg)

            print(f"  [+] DA GUI BAO CAO QUA EMAIL THANH CONG: {recipients_str}!")
            return True
        except Exception as e:
            print(f"  [!] Gui email bao cao that bai: {e}")
            return False

    @classmethod
    def send_asset_alert(
        cls,
        email_config: Dict[str, Any],
        missing_tags: list,
        upcoming_episodes: list
    ) -> bool:
        """Gửi email cảnh báo khi phát hiện các tập sắp chiếu thiếu ảnh 3D Pixar."""
        email_config = cls.resolve_email_config(email_config)
        if not email_config or not email_config.get("enabled", False):
            return False

        sender_email = email_config.get("sender_email")
        app_password = email_config.get("app_password")
        receiver_email = email_config.get("receiver_email", sender_email)
        smtp_server = email_config.get("smtp_server", "smtp.gmail.com")
        smtp_port = int(email_config.get("smtp_port", 465))

        if not sender_email or not app_password or not receiver_email:
            return False

        from datetime import datetime
        cur_time = datetime.now().strftime("%d/%m %H:%M")
        subject = f"⚠️ [CẢNH BÁO KHO ẢNH {cur_time}] Thiếu {len(missing_tags)} ảnh 3D Pixar cho các tập sắp chiếu 18h/00h"

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"With Love for Kids <{sender_email}>"
        msg["To"] = receiver_email

        tags_html = "".join([
            f'<span style="display:inline-block; background:#FEF3C7; color:#B45309; font-weight:bold; '
            f'padding:6px 14px; margin:4px; border-radius:20px; border:1px solid #FDE68A;">{t.upper()}</span>'
            for t in missing_tags
        ])

        ep_html = "".join([
            f'<li style="margin-bottom:6px; color:#334155;"><b>{ep}</b></li>'
            for ep in upcoming_episodes
        ])

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head><meta charset="utf-8"></head>
        <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #F8FAFC; margin: 0; padding: 20px;">
            <div style="max-width: 600px; margin: 0 auto; background: #FFFFFF; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.05); border: 1px solid #E2E8F0;">
                <div style="background: linear-gradient(135deg, #F59E0B, #D97706); padding: 25px 20px; text-align: center; color: #FFFFFF;">
                    <h1 style="margin: 0; font-size: 20px; font-weight: bold;">⚠️ CẢNH BÁO: KHO ẢNH CHƯA ĐỦ ĐÁP ỨNG</h1>
                    <p style="margin: 5px 0 0; opacity: 0.95; font-size: 14px;">Hệ thống phát hiện các tập chiếu lúc 18:00 & 00:00 đang thiếu ảnh</p>
                </div>
                
                <div style="padding: 25px;">
                    <p style="color: #475569; font-size: 14px; line-height: 1.6; margin-top: 0;">
                        Xin chào, tiến trình kiểm tra buổi sáng phát hiện <b>{len(missing_tags)} từ vựng mới</b> chưa có ảnh minh họa chuẩn hoạt hình 3D Pixar:
                    </p>

                    <div style="background: #FFFBEB; border: 1px solid #FDE68A; border-radius: 8px; padding: 15px; margin: 15px 0; text-align: center;">
                        <p style="margin: 0 0 10px; font-size: 13px; font-weight: bold; color: #92400E;">DANH SÁCH TỪ VỰNG CẦN BỔ SUNG:</p>
                        {tags_html}
                    </div>

                    <div style="margin: 15px 0;">
                        <p style="margin: 0 0 8px; font-size: 13px; font-weight: bold; color: #475569;">Các tập bị ảnh hưởng:</p>
                        <ul style="padding-left: 20px; margin: 0;">
                            {ep_html}
                        </ul>
                    </div>

                    <div style="background: #EFF6FF; border-left: 4px solid #3B82F6; padding: 15px; border-radius: 4px; margin: 20px 0;">
                        <p style="margin: 0; font-size: 13px; color: #1E40AF; line-height: 1.5;">
                            👉 <b>Hành động đơn giản:</b> Bạn chỉ cần mở <b>Antigravity IDE</b> và gõ vào khung chat:<br>
                            <code style="background: #DBEAFE; padding: 2px 6px; border-radius: 4px; font-weight: bold;">Bổ sung ảnh</code><br>
                            AI sẽ tự động vẽ trọn gói 100% miễn phí và lưu ngay vào máy cho bạn!
                        </p>
                    </div>

                    <p style="text-align: center; color: #94A3B8; font-size: 12px; margin-top: 25px;">
                        Thông báo tự động từ Hệ thống Tool Video Cho Bé • Task Scheduler Windows
                    </p>
                </div>
            </div>
        </body>
        </html>
        """

        msg.attach(MIMEText(html_content, "html", "utf-8"))

        try:
            print(f"  [+] Dang gui email canh bao kho anh toi: {receiver_email}...")
            if smtp_port == 465:
                with smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=20) as server:
                    server.login(sender_email, app_password)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(smtp_server, smtp_port, timeout=20) as server:
                    server.starttls()
                    server.login(sender_email, app_password)
                    server.send_message(msg)
            print(f"  [✓] ĐÃ GỬI EMAIL CẢNH BÁO KHO ẢNH THÀNH CÔNG TỚI: {receiver_email}")
            return True
        except Exception as e:
            print(f"  [!] Lỗi gửi email cảnh báo kho ảnh: {e}")
            return False

    @classmethod
    def send_token_expiry_alert(
        cls,
        email_config: Dict[str, Any],
        days_old: float
    ) -> bool:
        """Gửi email nhắc nhở gia hạn Token YouTube khi bước sang ngày thứ 5-6 (chỉ gửi cho admin)."""
        email_config = cls.resolve_email_config(email_config)
        if not email_config or not email_config.get("enabled", False):
            return False

        sender_email = email_config.get("sender_email")
        app_password = email_config.get("app_password")
        receiver_email = email_config.get("receiver_email", sender_email)
        smtp_server = email_config.get("smtp_server", "smtp.gmail.com")
        smtp_port = int(email_config.get("smtp_port", 465))

        if not sender_email or not app_password or not receiver_email:
            return False

        from datetime import datetime
        cur_time = datetime.now().strftime("%d/%m %H:%M")
        subject = f"🔔 [NHẮC NHỞ HẠN TOKEN {cur_time}] Token YouTube đã dùng được {days_old:.1f} ngày"

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"With Love for Kids <{sender_email}>"
        msg["To"] = receiver_email

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head><meta charset="utf-8"></head>
        <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #F8FAFC; margin: 0; padding: 20px;">
            <div style="max-width: 600px; margin: 0 auto; background: #FFFFFF; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.05); border: 1px solid #E2E8F0;">
                <div style="background: linear-gradient(135deg, #3B82F6, #1D4ED8); padding: 25px 20px; text-align: center; color: #FFFFFF;">
                    <h1 style="margin: 0; font-size: 20px; font-weight: bold;">🔔 NHẮC NHỞ GIA HẠN TOKEN YOUTUBE</h1>
                    <p style="margin: 5px 0 0; opacity: 0.95; font-size: 14px;">Token đăng video tự động đang ở ngày thứ {days_old:.1f} / 7 ngày</p>
                </div>
                
                <div style="padding: 25px;">
                    <p style="color: #475569; font-size: 14px; line-height: 1.6; margin-top: 0;">
                        Xin chào, theo chính sách Testing của Google OAuth, Token YouTube có thời hạn 7 ngày. Hiện tại token của bạn đã được <b>{days_old:.1f} ngày</b>.
                    </p>

                    <div style="background: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 8px; padding: 15px; margin: 15px 0;">
                        <p style="margin: 0; font-size: 14px; color: #1E40AF; line-height: 1.6;">
                            👉 <b>Hành động cực kỳ đơn giản (mất 5 giây):</b><br>
                            1. Mở thư mục <code>d:\\VIDEO\\tool_video</code> trên máy tính.<br>
                            2. Nhấp đúp chuột vào file <b><code>DANG_NHAP_YOUTUBE.bat</code></b>.<br>
                            3. Trình duyệt tự mở lên -&gt; Bạn bấm <b>Cho phép (Allow)</b> là xong!
                        </p>
                    </div>

                    <p style="color: #64748B; font-size: 13px; line-height: 1.5;">
                        <i>Lưu ý: Ngay cả khi bạn bận chưa kịp gia hạn, video các ca 18:00 và 00:00 vẫn được dựng an toàn 100% và sẽ tự động tải bù ngay khi bạn bấm gia hạn.</i>
                    </p>

                    <p style="text-align: center; color: #94A3B8; font-size: 12px; margin-top: 25px;">
                        Thông báo định kỳ từ Hệ thống Tool Video Cho Bé • Task Scheduler Windows
                    </p>
                </div>
            </div>
        </body>
        </html>
        """

        msg.attach(MIMEText(html_content, "html", "utf-8"))

        try:
            print(f"  [+] Dang gui email nhac nho han token toi: {receiver_email}...")
            if smtp_port == 465:
                with smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=20) as server:
                    server.login(sender_email, app_password)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(smtp_server, smtp_port, timeout=20) as server:
                    server.starttls()
                    server.login(sender_email, app_password)
                    server.send_message(msg)
            print(f"  [✓] ĐÃ GỬI EMAIL NHẮC NHỞ HẠN TOKEN TỚI: {receiver_email}")
            return True
        except Exception as e:
            print(f"  [!] Lỗi gửi email nhắc nhở token: {e}")
            return False

