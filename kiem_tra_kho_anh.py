# -*- coding: utf-8 -*-
"""
KIỂM TRA KHO ẢNH 3D PIXAR CHO CÁC TẬP TIẾP THEO
================================================
Quét trước các tập chuẩn bị sản xuất lúc 18:00 và 00:00:
- Xác định các tập tiếp theo trong danh sách xoay vòng.
- Kiểm tra từng từ vựng xem đã có ảnh 3D Pixar xịn (>60KB) trong assets/kids/ chưa.
- Cảnh báo rõ ràng nếu thiếu ảnh để người dùng biết và nhờ IDE vẽ bổ sung trước giờ chiếu.
"""

import os
import sys
import json
from pathlib import Path

try:
    from dotenv import load_dotenv
    _env_file = Path(__file__).resolve().parent / ".env"
    if _env_file.is_file():
        load_dotenv(_env_file)
except Exception:
    pass

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

WORKSPACE_DIR = Path(__file__).resolve().parent
TRACKER_FILE = WORKSPACE_DIR / "data" / "kids_series_tracker.json"
if not TRACKER_FILE.is_file() and (WORKSPACE_DIR / "kids_series_tracker.json").is_file():
    TRACKER_FILE = WORKSPACE_DIR / "kids_series_tracker.json"
ASSETS_DIR = WORKSPACE_DIR / "assets" / "kids"

from core.researcher import PRESCHOOL_CURRICULUM_BANK


def show_popup_alert(missing_tags, upcoming_ep_titles):
    try:
        import tkinter as tk

        root = tk.Tk()
        root.title("CẢNH BÁO KHO ẢNH 3D - TOOL VIDEO")
        root.attributes("-topmost", True)
        root.geometry("540x300")
        root.resizable(False, False)
        root.configure(bg="#F8FAFC")

        screen_w = root.winfo_screenwidth()
        screen_h = root.winfo_screenheight()
        x = (screen_w - 540) // 2
        y = (screen_h - 300) // 2
        root.geometry(f"540x300+{x}+{y}")

        # Tiêu đề
        lbl_title = tk.Label(
            root,
            text="⚠️ CẢNH BÁO: THIẾU ẢNH CHO TẬP SẮP CHIẾU!",
            font=("Segoe UI", 13, "bold"),
            fg="#D97706",
            bg="#F8FAFC"
        )
        lbl_title.pack(pady=(18, 5))

        msg = (
            f"Các đợt sản xuất sắp tới lúc 18:00 và 00:00\n"
            f"đang thiếu {len(missing_tags)} ảnh 3D Pixar cho từ vựng mới:\n\n"
            f"👉 Từ vựng thiếu: {', '.join(missing_tags)}\n\n"
            f"💡 Giải pháp: Mở Antigravity IDE và nhắn tôi:\n"
            f"\"Hãy tạo ảnh 3D Pixar cho các từ: {', '.join(missing_tags)}\""
        )
        lbl_sub = tk.Label(
            root,
            text=msg,
            font=("Segoe UI", 10),
            fg="#334155",
            bg="#F8FAFC",
            justify="center"
        )
        lbl_sub.pack(pady=5)

        btn_frame = tk.Frame(root, bg="#F8FAFC")
        btn_frame.pack(pady=15)

        remaining = [120]

        btn_close = tk.Button(
            btn_frame,
            text=f"✓ ĐÃ HIỂU (Đóng sau {remaining[0]}s)",
            font=("Segoe UI", 10, "bold"),
            bg="#2563EB",
            fg="#FFFFFF",
            activebackground="#1D4ED8",
            padx=15,
            pady=6,
            relief="flat",
            cursor="hand2",
            command=root.destroy
        )
        btn_close.pack(side="left", padx=10)

        def tick():
            remaining[0] -= 1
            if remaining[0] <= 0:
                try:
                    root.destroy()
                except Exception:
                    pass
            else:
                try:
                    btn_close.config(text=f"✓ ĐÃ HIỂU (Đóng sau {remaining[0]}s)")
                    root.after(1000, tick)
                except Exception:
                    pass

        root.after(1000, tick)
        root.mainloop()
    except Exception as e:
        print(f"  [!] Không thể hiển thị popup GUI: {e}")


def audit_upcoming_assets(lookahead_episodes=4, popup=False):
    if not TRACKER_FILE.is_file():
        print(f"[!] Không tìm thấy {TRACKER_FILE}")
        return []

    with open(TRACKER_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    categories_order = data.get("categories_order", [])
    ptr = data.get("current_category_pointer", 0)
    series_map = data.get("series", {})

    print("=" * 70)
    print("      KIỂM TRA ĐỘ ĐẦY ĐỦ CỦA KHO ẢNH 3D CHO CÁC TẬP TIẾP THEO")
    print("=" * 70)

    total_cats = len(categories_order)
    checked_jobs = []

    for offset in range(total_cats):
        if len(checked_jobs) >= lookahead_episodes:
            break
        curr_idx = (ptr + offset) % total_cats
        cat_id = categories_order[curr_idx]
        s = series_map.get(cat_id, {})
        cat_name = s.get("display_name", cat_id)

        pending_ep = None
        for ep in s.get("episodes", []):
            if ep.get("status") in ["pending", "pending_upload"]:
                pending_ep = ep
                break

        if not pending_ep:
            from core.researcher import KidsCurriculumResearcher
            used_words = KidsCurriculumResearcher.get_used_vocabulary(data, cat_id)
            bank = PRESCHOOL_CURRICULUM_BANK.get(cat_id, [])
            best_cand = None
            max_new = 0
            for candidate in bank:
                cand_words = set(candidate.get("words", []))
                new_count = len(cand_words - used_words)
                if new_count > max_new:
                    max_new = new_count
                    best_cand = candidate

            next_unit = best_cand if (best_cand and max_new > 0) else None
            if not next_unit and bank:
                next_unit = bank[len(s.get("episodes", [])) % len(bank)]

            if next_unit:
                pending_ep = {
                    "episode": len(s.get("episodes", [])) + 1,
                    "title": next_unit.get("title"),
                    "is_future_bank": True,
                    "tags": next_unit.get("tags", [])
                }

        if pending_ep:
            checked_jobs.append((cat_id, cat_name, pending_ep))

    total_missing = []
    upcoming_titles = []
    for idx, (cat_id, cat_name, ep) in enumerate(checked_jobs, 1):
        ep_title = ep.get("title", f"Tập {ep.get('episode')}")
        ep_num = ep.get("episode", 1)
        upcoming_titles.append(ep_title)

        tags = []
        if "tags" in ep:
            tags = ep["tags"]
        elif "scenes" in ep:
            tags = [sc.get("image_tag") for sc in ep.get("scenes", []) if sc.get("image_tag")]

        missing_tags = []
        ready_tags = []
        for tag in tags:
            img_file = ASSETS_DIR / f"{tag}.jpg"
            if img_file.is_file() and img_file.stat().st_size > 60000:
                ready_tags.append(tag)
            else:
                missing_tags.append(tag)
                total_missing.append(tag)

        print(f"\n[{idx}] {cat_name} -> Tập {ep_num}: '{ep_title}'")
        print(f"    - Từ vựng cần dùng: {tags}")
        if missing_tags:
            print(f"    ❌ THIẾU {len(missing_tags)} ẢNH: {missing_tags}")
            print(f"    ✓ Đã có sẵn: {ready_tags if ready_tags else 'Chưa có'}")
        else:
            print(f"    ✅ ĐỦ 100% ẢNH 3D: {ready_tags}")

    print("\n" + "=" * 70)
    print("                      TỔNG KẾT & KHUYẾN NGHỊ")
    print("=" * 70)
    unique_missing = list(dict.fromkeys(total_missing))
    if unique_missing:
        print(f"⚠️  PHÁT HIỆN {len(unique_missing)} TỪ VỰNG CHƯA CÓ ẢNH 3D:")
        print(f"    👉 Danh sách: {', '.join(unique_missing)}")
        print("\n💡 HÀNH ĐỘNG CẦN THIẾT:")
        print("   Hãy mở Antigravity IDE và nhắn tôi một câu:")
        print(f"   'Hãy tạo ảnh 3D Pixar cho các từ: {', '.join(unique_missing)}'")
        print("   Tôi sẽ dùng công cụ nội bộ của IDE vẽ trọn gói ngay cho bạn (Miễn phí 100%)!")

        # 1. Gửi email cảnh báo tới chủ kênh (ưu tiên cấu hình từ .env)
        from core.mailer import EmailNotifier
        email_conf = EmailNotifier.resolve_email_config(data.get("email_notification", {}))
        if email_conf.get("enabled", False):
            try:
                EmailNotifier.send_asset_alert(email_conf, unique_missing, upcoming_titles)
            except Exception as e:
                print(f"  [!] Lưu ý gửi email cảnh báo: {e}")
        
        # 2. Hiển thị popup trên màn hình Windows nếu có cờ --popup
        if popup:
            show_popup_alert(unique_missing, upcoming_titles)
    else:
        print("🎉 TẤT CẢ HÌNH ẢNH ĐỀU ĐÃ SẴN SÀNG 100%!")
        print("👉 Các mốc sản xuất tự động lúc 18:00 và 00:00 sẽ diễn ra hoàn hảo.")

    # 3. KIỂM TRA HẠN TOKEN YOUTUBE (Tự động nhắc gia hạn trước khi chạm mốc 7 ngày)
    token_file = WORKSPACE_DIR / "data" / "token.json"
    if not token_file.is_file() and (WORKSPACE_DIR / "token.json").is_file():
        token_file = WORKSPACE_DIR / "token.json"
    if token_file.is_file():
        from datetime import datetime
        mtime = datetime.fromtimestamp(token_file.stat().st_mtime)
        age_days = (datetime.now() - mtime).total_seconds() / 86400.0
        print(f"\n[+] Kiểm tra tuổi thọ Token YouTube: Đã sử dụng {age_days:.1f} / 7.0 ngày.")
        if age_days >= 5.5:
            print(f"  ⚠️ CẢNH BÁO: Token sắp hết hạn 7 ngày! Đang gửi email nhắc gia hạn...")
            from core.mailer import EmailNotifier
            email_conf = EmailNotifier.resolve_email_config(data.get("email_notification", {}))
            if email_conf.get("enabled", False):
                try:
                    EmailNotifier.send_token_expiry_alert(email_conf, days_old=age_days)
                except Exception as e:
                    print(f"  [!] Lưu ý gửi email nhắc token: {e}")
        else:
            print(f"  ✓ Token YouTube còn mới ({age_days:.1f} ngày tuổi), an tâm sử dụng.")
    print("=" * 70)

    return unique_missing



if __name__ == "__main__":
    popup_flag = "--popup" in sys.argv
    audit_upcoming_assets(lookahead_episodes=4, popup=popup_flag)

