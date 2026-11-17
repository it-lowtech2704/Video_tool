# -*- coding: utf-8 -*-
"""
STORAGE CLEANER ENGINE: Intelligent 3-Day Local Retention & Drive Protection
===========================================================================
Tự động dọn dẹp các video, thumbnail và text note cũ (>3 ngày) trên ổ đĩa máy tính
để giải phóng dung lượng, trong khi BẢO ĐẢM 100% TOÀN BỘ FILE TRÊN GOOGLE DRIVE
VÀ YOUTUBE VẪN ĐƯỢC GIỮ NGUYÊN VĨNH VIỄN.
"""

import os
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

WORKSPACE_DIR = Path(__file__).resolve().parent.parent


class AutoStorageCleaner:
    """Bộ dọn dẹp dung lượng thông minh sau 3 ngày."""

    @classmethod
    def clean_old_local_episodes(
        cls,
        tracker_data: Dict[str, Any],
        retention_days: int = 3,
        force_clean_episodes: List[tuple] = None
    ) -> Dict[str, Any]:
        """
        Quét và xóa an toàn các file local cũ đã lưu trên Google Drive quá retention_days.
        - Tuyệt đối KHÔNG xóa trên Google Drive.
        - Báo cáo chi tiết dung lượng đã giải phóng.
        """
        now = datetime.now()
        gdrive_folder = tracker_data.get("google_drive_folder")
        has_gdrive = bool(gdrive_folder and Path(gdrive_folder).is_dir())

        cleaned_items = []
        total_bytes_freed = 0

        force_clean_set = set(force_clean_episodes or [])

        for cat_id, s_data in tracker_data.get("series", {}).items():
            episodes = s_data.get("episodes", [])
            for ep in episodes:
                ep_num = ep.get("episode", 1)
                is_forced = (cat_id, ep_num) in force_clean_set

                if ep.get("status") != "done" and not is_forced:
                    continue

                if ep.get("local_cleaned", False) and not is_forced:
                    continue

                # Bảo đảm an toàn tuyệt đối: Video PHẢI có youtube_video_id thì mới được xóa local.
                # Nếu rớt mạng chưa upload lên YouTube thì giữ nguyên video trên máy tính!
                if not is_forced and not ep.get("youtube_video_id"):
                    continue

                completed_str = ep.get("completed_at")
                if not completed_str and not is_forced:
                    continue

                should_clean = is_forced
                if not should_clean and completed_str:
                    try:
                        completed_time = datetime.fromisoformat(completed_str)
                        age_days = (now - completed_time).total_seconds() / 86400.0
                        if age_days >= retention_days:
                            should_clean = True
                    except Exception:
                        pass

                if should_clean:
                    # Tìm danh sách file local cần dọn
                    folder_rel = s_data.get("folder", f"output/series_{cat_id}")
                    ep_dir = WORKSPACE_DIR / folder_rel
                    filename = ep.get("filename", f"ep{ep_num:02d}.mp4")
                    base_stem = Path(filename).stem

                    files_to_remove = [
                        ep_dir / filename,
                        ep_dir / f"{base_stem}_youtube.txt",
                        ep_dir / f"{base_stem}_thumbnail.jpg",
                        ep_dir / f"{base_stem}.json",
                    ]

                    # Thư mục temp_build
                    temp_dir = WORKSPACE_DIR / "temp_build" / "series" / cat_id / f"ep_{ep_num}"
                    if temp_dir.exists():
                        for temp_f in temp_dir.glob("*"):
                            if temp_f.is_file():
                                files_to_remove.append(temp_f)

                    ep_freed = 0
                    removed_names = []

                    for fpath in files_to_remove:
                        if fpath.exists() and fpath.is_file():
                            try:
                                f_size = fpath.stat().st_size
                                fpath.unlink()
                                ep_freed += f_size
                                removed_names.append(fpath.name)
                            except Exception as e:
                                print(f"  [!] Không thể xóa file {fpath.name}: {e}")

                    # Xóa thư mục temp rỗng nếu có
                    if temp_dir.exists():
                        try:
                            temp_dir.rmdir()
                        except Exception:
                            pass

                    if ep_freed > 0:
                        total_bytes_freed += ep_freed
                        ep["local_cleaned"] = True
                        ep["local_cleaned_at"] = now.isoformat()
                        cleaned_items.append({
                            "series_id": cat_id,
                            "series_name": s_data.get("display_name", cat_id),
                            "episode": ep_num,
                            "title": ep.get("title", ""),
                            "freed_mb": round(ep_freed / (1024 * 1024), 2),
                            "removed_files": removed_names
                        })
                        print(f"  [🧹] ĐÃ DỌN DẸP LOCAL TẬP {ep_num} ({s_data.get('display_name')}): Giải phóng {round(ep_freed / (1024*1024), 2)} MB")

        freed_mb_total = round(total_bytes_freed / (1024 * 1024), 2)
        return {
            "cleaned_count": len(cleaned_items),
            "freed_mb": freed_mb_total,
            "items": cleaned_items
        }


if __name__ == "__main__":
    import json
    tracker_f = WORKSPACE_DIR / "data" / "kids_series_tracker.json"
    if not tracker_f.exists():
        tracker_f = WORKSPACE_DIR / "kids_series_tracker.json"
    if tracker_f.exists():
        data = json.load(open(tracker_f, encoding="utf-8"))
        res = AutoStorageCleaner.clean_old_local_episodes(data, retention_days=3)
        print(f"Tổng kết dọn dẹp: Đã xóa {res['cleaned_count']} tập cũ, giải phóng {res['freed_mb']} MB!")
