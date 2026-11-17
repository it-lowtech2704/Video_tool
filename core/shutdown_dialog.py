# -*- coding: utf-8 -*-
"""
SHUTDOWN DIALOG: 1-Click Cancelable Nightly Shutdown Timer
==========================================================
Hiển thị hộp thoại đếm ngược 120 giây sau khi xuất bản xong lúc 00:00.
Người dùng chỉ cần click 1 nút 'HỦY TẮT MÁY' là máy tính sẽ giữ nguyên mở.
Nếu đang ngủ không bấm gì, sau 120s máy sẽ tự tắt để tiết kiệm điện.
"""

import os
import sys
import time

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

def show_shutdown_countdown(timeout_seconds=120, force=False):
    now_hour = time.localtime().tm_hour
    # Khung giờ ban ngày (06:00 đến 22:59, ví dụ 18h00 chiều): KHÔNG tắt máy để người dùng tiếp tục làm việc!
    is_night_time = (23 <= now_hour or now_hour < 6)
    if not is_night_time and not force:
        try:
            print(f"  [i] Khung gio ban ngay ({now_hour}h): Hoan tat xuat ban, giu nguyen may tinh de lam viec.")
        except Exception:
            pass
        return

    try:
        import tkinter as tk
        from tkinter import ttk

        root = tk.Tk()
        root.title("THÔNG BÁO TẮT MÁY TỰ ĐỘNG - TOOL VIDEO")
        root.attributes("-topmost", True)
        root.geometry("520x280")
        root.resizable(False, False)
        root.configure(bg="#F8FAFC")

        # Đặt giữa màn hình
        screen_w = root.winfo_screenwidth()
        screen_h = root.winfo_screenheight()
        x = (screen_w - 520) // 2
        y = (screen_h - 280) // 2
        root.geometry(f"520x280+{x}+{y}")

        remaining = [timeout_seconds]
        cancelled = [False]

        # Tiêu đề
        lbl_title = tk.Label(
            root,
            text="🎉 ĐÃ XUẤT BẢN & ĐỒNG BỘ VIDEO XONG!",
            font=("Segoe UI", 14, "bold"),
            fg="#16A34A",
            bg="#F8FAFC"
        )
        lbl_title.pack(pady=(20, 5))

        lbl_sub = tk.Label(
            root,
            text="Hệ thống đã hoàn tất mọi công việc lúc 00:00.",
            font=("Segoe UI", 11),
            fg="#475569",
            bg="#F8FAFC"
        )
        lbl_sub.pack()

        # Đồng hồ đếm ngược
        lbl_timer = tk.Label(
            root,
            text=f"Máy tính sẽ tự tắt sau: {remaining[0]} giây",
            font=("Segoe UI", 16, "bold"),
            fg="#DC2626",
            bg="#F8FAFC"
        )
        lbl_timer.pack(pady=15)

        def on_cancel():
            cancelled[0] = True
            root.destroy()
            print("  [✓] Nguoi dung da bam HUY TAT MAY. May tinh tiep tuc hoat dong binh thuong.")

        def on_shutdown_now():
            root.destroy()
            os.system("shutdown /s /f /t 0")

        # Nút bấm lớn
        btn_frame = tk.Frame(root, bg="#F8FAFC")
        btn_frame.pack(pady=10)

        btn_cancel = tk.Button(
            btn_frame,
            text="🟢 HỦY TẮT MÁY (TÔI ĐANG DÙNG)",
            font=("Segoe UI", 11, "bold"),
            bg="#22C55E",
            fg="#FFFFFF",
            activebackground="#16A34A",
            padx=15,
            pady=8,
            relief="flat",
            cursor="hand2",
            command=on_cancel
        )
        btn_cancel.pack(side="left", padx=10)

        btn_shut = tk.Button(
            btn_frame,
            text="🔴 TẮT MÁY NGAY",
            font=("Segoe UI", 10),
            bg="#E2E8F0",
            fg="#475569",
            padx=10,
            pady=8,
            relief="flat",
            cursor="hand2",
            command=on_shutdown_now
        )
        btn_shut.pack(side="left", padx=10)

        def tick():
            if cancelled[0]:
                return
            remaining[0] -= 1
            if remaining[0] <= 0:
                root.destroy()
                print("  [!] Het thoi gian cho. Dang tu dong tat nguon...")
                os.system("shutdown /s /f /t 0")
            else:
                lbl_timer.config(text=f"Máy tính sẽ tự tắt sau: {remaining[0]} giây")
                root.after(1000, tick)

        root.after(1000, tick)
        root.protocol("WM_DELETE_WINDOW", on_cancel)
        root.mainloop()

    except Exception as e:
        print(f"Fallback shutdown: {e}")
        os.system(f"shutdown /s /t {timeout_seconds} /c \"May se tu tat sau 2 phut de tiet kiem dien.\"")

if __name__ == "__main__":
    sec = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    show_shutdown_countdown(sec)
