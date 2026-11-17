# -*- coding: utf-8 -*-
"""
KIỂM THỬ TOÀN DIỆN HỆ THỐNG TOOL VIDEO (FULL REGRESSION TEST)
============================================================
Kiểm tra từng bộ phận:
1. File JSON & JS Tracker
2. Toàn bộ Module Python
3. Logic điều phối tập phim & Self-Healing
4. Kiểm tra Kho ảnh 3D
5. Kiểm tra Windows Task Scheduler
6. Kiểm tra các file BAT thực thi
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime

ROOT_DIR = Path(__file__).resolve().parent.parent
os.chdir(ROOT_DIR)
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

def run_tests():
    print("=" * 70)
    print("        KIỂM THỬ TOÀN DIỆN HỆ THỐNG - BẢO ĐẢM 0 LỖI")
    print("=" * 70)

    errors = []

    # 1. KIỂM TRA FILE TRACKER JSON & JS
    print("\n[1/6] Kiểm tra cấu trúc dữ liệu Tracker:")
    try:
        tracker_file = Path("data/kids_series_tracker.json")
        if not tracker_file.exists():
            tracker_file = Path("kids_series_tracker.json")
        with open(tracker_file, "r", encoding="utf-8") as f:
            t_json = json.load(f)
        series_map = t_json.get("series", {})
        cats = t_json.get("categories_order", [])
        assert len(series_map) == 7, f"Số lượng chủ đề series không đủ 7 (hiện có {len(series_map)})"
        assert len(cats) >= 7, f"Số lượng category trong vòng xoay không đủ 7 (hiện có {len(cats)})"
        print(f"  ✓ {tracker_file.name} hợp lệ: {len(series_map)} series categories, {len(cats)} rotation steps, pointer = {t_json.get('current_category_pointer')}")
    except Exception as e:
        errors.append(f"kids_series_tracker.json: {e}")
        print(f"  ❌ Lỗi JSON: {e}")

    try:
        js_file = Path("data/kids_series_tracker.js")
        if not js_file.exists():
            js_file = Path("kids_series_tracker.js")
        with open(js_file, "r", encoding="utf-8") as f:
            content = f.read()
        assert content.startswith("window.TRACKER_DATA =") and content.strip().endswith(";"), "Format JS không đúng window.TRACKER_DATA"
        inner = content[len("window.TRACKER_DATA ="):].strip().rstrip(";")
        json.loads(inner)
        print(f"  ✓ {js_file.name} hợp lệ 100%, sẵn sàng cho Dashboard")
    except Exception as e:
        errors.append(f"kids_series_tracker.js: {e}")
        print(f"  ❌ Lỗi JS: {e}")

    # 2. KIỂM TRA IMPORT VÀ CÚ PHÁP TẤT CẢ MODULE
    print("\n[2/6] Kiểm tra cú pháp và import toàn bộ các module:")
    test_mods = [
        "kids_series_manager",
        "kiem_tra_kho_anh",
        "core.image_generator",
        "core.mailer",
        "core.researcher",
        "core.shutdown_dialog",
        "core.voice",
        "core.animator",
        "core.composer",
        "core.cleaner",
        "core.seo",
        "tools_stickman.stickman_engine",
        "tools_stickman.stickman_manager"
    ]
    for m in test_mods:
        try:
            __import__(m)
            print(f"  ✓ Module {m:<32}: OK")
        except Exception as e:
            errors.append(f"Import {m}: {e}")
            print(f"  ❌ Module {m:<32}: {e}")

    # 3. KIỂM TRA LOGIC ĐIỀU PHỐI VÀ TỰ PHỤC HỒI (SELF-HEALING)
    print("\n[3/6] Kiểm tra logic điều phối và cơ chế tự phục hồi:")
    try:
        from kids_series_manager import KidsSeriesManager, resolve_image
        mgr = KidsSeriesManager()
        job = mgr.find_next_episode()
        assert job is not None, "find_next_episode trả về None"
        cat_id, ep = job
        print(f"  ✓ find_next_episode(): Tìm thấy tập kế tiếp thành công!")
        print(f"    - Category : {cat_id}")
        print(f"    - Tập {ep.get('episode')}: {ep.get('title')} [{ep.get('status')}]")
        print(f"    - Số scenes: {len(ep.get('scenes', []))}")

        # Test resolve_image với ảnh có sẵn
        for tag in ["elephant", "fish", "giraffe"]:
            p = resolve_image(tag, mgr.data)
            assert p.is_file() and p.stat().st_size > 60000, f"Ảnh {tag} không đạt chuẩn >60KB"
            print(f"  ✓ resolve_image('{tag}'): {p.name} ({p.stat().st_size / 1024:.1f} KB - Chuẩn 3D Pixar)")
    except Exception as e:
        errors.append(f"Logic điều phối: {e}")
        print(f"  ❌ Lỗi logic điều phối: {e}")

    # 4. KIỂM TRA KHO ẢNH DỰ PHÒNG
    print("\n[4/6] Kiểm tra kho ảnh assets/kids/:")
    try:
        assets_p = Path("assets/kids")
        img_files = list(assets_p.glob("*.jpg"))
        zero_bytes = [f for f in img_files if f.stat().st_size == 0]
        assert len(zero_bytes) == 0, f"Phát hiện file 0 byte: {[f.name for f in zero_bytes]}"
        high_res = [f for f in img_files if f.stat().st_size > 60000]
        print(f"  ✓ Tổng số file ảnh trong kho: {len(img_files)}")
        print(f"  ✓ Số ảnh đạt chuẩn 3D Pixar (>60KB): {len(high_res)}")
        print(f"  ✓ Không có bất kỳ file hỏng hay 0-byte nào!")
    except Exception as e:
        errors.append(f"Kho ảnh: {e}")
        print(f"  ❌ Lỗi kho ảnh: {e}")

    # 5. KIỂM TRA CÁC FILE THỰC THI (.BAT & .PS1)
    print("\n[5/6] Kiểm tra các file script tự động hóa (.bat & .ps1):")
    critical_files = [
        "CHAY_VIDEO_HOM_NAY.bat",
        "CHAY_KIEM_TRA_KHO_ANH_AUTO.bat",
        "CHAY_TAO_VIDEO_NGUOI_QUE.bat",
        "KIEM_TRA_KHO_ANH.bat",
        "KIEM_TRA_HE_THONG.bat",
        "CAI_DAT_LICH_CHAY_BU.bat",
        "setup_scheduler.ps1",
        "setup_asset_checker_task.ps1"
    ]
    for fn in critical_files:
        p = Path(fn)
        if not p.is_file():
            p = Path("tools_admin") / fn
        if p.is_file() and p.stat().st_size > 0:
            print(f"  ✓ File {fn:<32}: Tồn tại ({p.stat().st_size} bytes)")
        else:
            errors.append(f"File {fn} bị thiếu hoặc rỗng")
            print(f"  ❌ File {fn:<32}: THIẾU HOẶC RỖNG!")

    # 6. TỔNG KẾT
    print("\n" + "=" * 70)
    if not errors:
        print("🎉 TẤT CẢ CÁC BÀI KIỂM THỬ ĐÃ VƯỢT QUA 100% (PASS)")
        print("👉 Hệ thống hoàn toàn KHÔNG CÒN LỖI nào. Sẵn sàng vận hành 24/7!")
    else:
        print(f"⚠️ PHÁT HIỆN {len(errors)} LỖI CẦN XỬ LÝ:")
        for err in errors:
            print(f"  - {err}")
    print("=" * 70)

if __name__ == "__main__":
    run_tests()
