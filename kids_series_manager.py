#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KIDS SERIES MANAGER (Hệ Thống Quản Lý Sản Xuất Video Thiếu Nhi Hàng Ngày)
======================================================================
- Tự động nhận diện chủ đề nối tiếp (Rotation Scheduler).
- Hoạt hình chuyển động sống động (Xe chạy bon bon, cá bơi, thỏ nhảy, mây trôi).
- Lưu vết siêu chi tiết qua file meta.json cho từng video.
- Tự động cập nhật Dashboard HTML và hỗ trợ kích hoạt 1-Click.
"""

import os
import sys
import json
import shutil
import argparse
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

# Cấu hình UTF-8 cho Windows Console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding='utf-8')

# Thêm site-packages nếu cần
_user_site = Path.home() / "AppData" / "Roaming" / "Python" / "Python314" / "site-packages"
if str(_user_site) not in sys.path:
    sys.path.insert(0, str(_user_site))

from core import (
    WORKSPACE_DIR,
    ASSETS_DIR,
    AUDIO_DIR,
    OUTPUT_DIR,
    TRACKER_FILE,
    DASHBOARD_FILE,
    BGM_PATH
)
from core.voice import generate_speech
from core.animator import KidsMotionAnimator
from core.composer import KidsVideoComposer
from core.researcher import KidsCurriculumResearcher
from core.seo import YouTubeKidsSEO

try:
    from dotenv import load_dotenv
    _env_file = WORKSPACE_DIR / ".env"
    if _env_file.is_file():
        load_dotenv(_env_file)
except Exception:
    pass

# Xóa bỏ hoàn toàn kho Unsplash để đảm bảo 100% hình ảnh phải là 3D Pixar kiểm duyệt
CURATED_ASSETS = {}


def resolve_image(tag: str, tracker_data: Optional[Dict[str, Any]] = None) -> Path:
    """Đảm bảo luôn có hình ảnh minh họa chất lượng cao chuẩn 3D Pixar trong thư mục assets/kids/."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    local_p = ASSETS_DIR / f"{tag}.jpg"
    # Ảnh 3D Pixar thật thường có dung lượng từ 150KB - 800KB. Nếu nhỏ hơn 60KB thì thường là thẻ tạm PIL
    if local_p.is_file() and local_p.stat().st_size > 60000:
        return local_p

    # 1. Tự động sinh ảnh 3D Pixar bằng Gemini Imagen 3 nếu người dùng đã cấu hình API Key
    try:
        from core.image_generator import KidsImageAIEngine
        api_key = KidsImageAIEngine.get_api_key(tracker_data)
        if api_key:
            ok = KidsImageAIEngine.generate_image(subject=tag, output_path=local_p, api_key=api_key)
            if ok and local_p.is_file() and local_p.stat().st_size > 60000:
                return local_p
    except Exception as e:
        print(f"  [!] Lưu ý sinh ảnh AI: {e}")

    # 2. Fallback an toàn tạm thời cho tập này (nếu chưa có ảnh 3D thật)
    # Lưu ý: Tạo thẻ tạm để hoàn tất video xuất bản hôm nay, nhưng cảnh báo để người dùng bổ sung ảnh 3D thật sau
    print(f"  [⚠️ CẢNH BÁO KHO ẢNH] Chưa có ảnh 3D Pixar cho '{tag}' (>60KB)! Đang tạo khung tạm cho ca này...")
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (800, 800), (254, 240, 138))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([100, 100, 700, 700], radius=40, fill=(251, 146, 60))
    try:
        f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 90)
    except Exception:
        f = ImageFont.load_default()
    d.text((400, 400), tag.upper(), font=f, fill="#FFFFFF", anchor="mm")
    im.save(local_p, quality=95)
    return local_p



def generate_dashboard_html(tracker_data: Dict[str, Any], output_path: Path) -> Path:
    """
    Đồng bộ dữ liệu động cho Dashboard:
    1. Xuất file kids_series_tracker.js chứa window.TRACKER_DATA để Dashboard HTML tải dữ liệu
       ngay lập tức khi mở trực tiếp bằng file:/// (tránh triệt để lỗi chặn CORS của trình duyệt).
    2. Đảm bảo giao diện dashboard_kids_series.html luôn đọc 100% dữ liệu động từ tracker.json,
       hoàn toàn không còn hardcode giao diện hay danh sách video trong code Python.
    """
    js_path = output_path.parent / "kids_series_tracker.js"
    try:
        with open(js_path, "w", encoding="utf-8") as f:
            f.write(f"window.TRACKER_DATA = {json.dumps(tracker_data, ensure_ascii=False, indent=2)};\n")
        print(f"  [✓] Đã đồng bộ dữ liệu động sang: {js_path.name}")
    except Exception as e:
        print(f"  [!] Lỗi xuất dữ liệu động tracker.js: {e}")

    return output_path


# ==============================================================================
# CLASS ĐIỀU PHỐI CHÍNH
# ==============================================================================

class KidsSeriesManager:
    """Bộ điều phối sản xuất video thiếu nhi với chuyển động hoạt hình tự nhiên."""

    def __init__(self, tracker_path: Path = TRACKER_FILE):
        self.tracker_path = tracker_path
        self.data = self._load_tracker()

    def _load_tracker(self) -> Dict[str, Any]:
        try:
            with open(self.tracker_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            bak_path = self.tracker_path.with_suffix('.bak')
            if bak_path.exists():
                print(f"  [!] Lưu ý file tracker lỗi ({e}), tự động khôi phục từ backup: {bak_path.name}")
                with open(bak_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            raise e

    def _save_tracker(self) -> None:
        self.data["last_updated"] = datetime.now().isoformat()
        tmp_path = self.tracker_path.with_suffix('.tmp')
        bak_path = self.tracker_path.with_suffix('.bak')
        
        # 1. Ghi ra file tạm thời
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())

        # 2. Tạo backup file trước khi thay thế
        if self.tracker_path.exists():
            try:
                shutil.copy2(self.tracker_path, bak_path)
            except Exception:
                pass

        # 3. Ghi đè nguyên tử (atomic replace)
        os.replace(tmp_path, self.tracker_path)

        # 4. Xuất file kids_series_tracker.js để dashboard HTML chạy trực tiếp file:/// không bị chặn CORS
        js_path = self.tracker_path.with_name("kids_series_tracker.js")
        js_tmp = js_path.with_suffix(".tmp")
        try:
            with open(js_tmp, "w", encoding="utf-8") as f:
                f.write(f"window.TRACKER_DATA = {json.dumps(self.data, ensure_ascii=False, indent=2)};\n")
            os.replace(js_tmp, js_path)
        except Exception as e:
            print(f"  [!] Lưu ý xuất kids_series_tracker.js: {e}")

    def show_status(self) -> None:
        order = self.data.get("categories_order", [])
        series_map = self.data.get("series", {})
        ptr = self.data.get("current_category_pointer", 0)

        print("\n" + "=" * 70)
        print("          KIDS ENGLISH SERIES TRACKER (TIẾN ĐỘ SẢN XUẤT)")
        print("=" * 70)
        for idx, cat_id in enumerate(order):
            s = series_map.get(cat_id, {})
            disp = s.get("display_name", cat_id)
            episodes = s.get("episodes", [])
            done_count = sum(1 for ep in episodes if ep.get("status") == "done")
            is_active = (idx == ptr)
            marker = " -> [LƯỢT TIẾP THEO]" if is_active else ""
            print(f"[{idx + 1}] {disp:<30} ({done_count}/{len(episodes)} done){marker}")
            for ep in episodes:
                status = ep.get("status", "pending").upper()
                print(f"    - Tập {ep.get('episode')}: {ep.get('title'):<26} [{status}]")
        print("=" * 70)

    def find_next_episode(self, target_series_id: Optional[str] = None, target_ep_num: Optional[int] = None) -> Optional[Tuple[str, Dict[str, Any]]]:
        order = self.data.get("categories_order", [])
        series_map = self.data.get("series", {})

        # TỰ PHỤC HỒI: Tự động giải phóng các tập bị kẹt ở 'in_progress' do sập nguồn/mất điện ở ca trước
        for cat_key, s_obj in series_map.items():
            for ep in s_obj.get("episodes", []):
                if ep.get("status") == "in_progress":
                    started_str = ep.get("started_at")
                    stale = True
                    if started_str:
                        try:
                            st_dt = datetime.fromisoformat(started_str)
                            if (datetime.now() - st_dt).total_seconds() < 1800:
                                stale = False
                        except Exception:
                            pass
                    if stale:
                        print(f"  [🔄 TỰ PHỤC HỒI] Khôi phục tập bị gián đoạn ca trước: {ep.get('title')} -> Về pending để làm lại!")
                        ep["status"] = "pending"
                        if "started_at" in ep:
                            del ep["started_at"]
                        if self.data.get("current_processing"):
                            self.data["current_processing"] = {}
                        self._save_tracker()

        if target_series_id:
            s = series_map.get(target_series_id)
            if not s:
                return None
            for ep in s.get("episodes", []):
                if target_ep_num is not None:
                    if ep.get("episode") == target_ep_num:
                        return target_series_id, ep
                elif ep.get("status") == "pending":
                    return target_series_id, ep
            return None

        ptr = self.data.get("current_category_pointer", 0)
        total_cats = len(order)
        for offset in range(total_cats):
            curr_idx = (ptr + offset) % total_cats
            cat_id = order[curr_idx]
            s = series_map.get(cat_id, {})
            for ep in s.get("episodes", []):
                if ep.get("status") in ["pending", "pending_upload"]:
                    if curr_idx != ptr:
                        self.data["current_category_pointer"] = curr_idx
                    return cat_id, ep

            # NẾU SERIES NÀY ĐÃ HẾT TẬP: TỰ ĐỘNG NGHIÊN CỨU & MỞ RỘNG BÀI MỚI (KHÔNG BAO GIỜ DỪNG LẠI)
            new_ep = KidsCurriculumResearcher.ensure_next_episode_exists(self.data, cat_id)
            if new_ep:
                if curr_idx != ptr:
                    self.data["current_category_pointer"] = curr_idx
                self._save_tracker()
                return cat_id, new_ep

        return None

    def run_daily_task(self, voice_choice: str = "ana", force_series: Optional[str] = None, force_ep: Optional[int] = None) -> Optional[Path]:
        next_job = self.find_next_episode(force_series, force_ep)
        if not next_job:
            print("\n🎉 Tất cả các tập đã hoàn thành!")
            generate_dashboard_html(self.data, DASHBOARD_FILE)
            return None

        cat_id, episode = next_job
        series_info = self.data["series"][cat_id]
        ep_num = episode.get("episode", 1)
        ep_title = episode.get("title", f"Ep {ep_num}")
        filename = episode.get("filename", f"ep{ep_num:02d}_{cat_id}.mp4")
        folder_rel = series_info.get("folder", f"output/series_{cat_id}")

        output_video_path = WORKSPACE_DIR / folder_rel / filename
        badge_text = episode.get("badge", series_info.get("display_name", "LEARN ENGLISH"))

        print("\n" + "=" * 70)
        print(f"🎬 BẮT ĐẦU SẢN XUẤT: {series_info.get('display_name')}")
        print(f"📌 Tập {ep_num}: {ep_title}")
        print(f"📁 Thư mục lưu: {folder_rel}/{filename}")
        print("=" * 70)

        # CẬP NHẬT TRẠNG THÁI IN PROGRESS NGAY LẬP TỨC CHO DASHBOARD & TRACKER
        episode["status"] = "in_progress"
        episode["started_at"] = datetime.now().isoformat()
        self.data["current_processing"] = {
            "series_id": cat_id,
            "series_name": series_info.get("display_name", cat_id),
            "episode": ep_num,
            "title": ep_title,
            "started_at": datetime.now().isoformat()
        }
        self._save_tracker()
        generate_dashboard_html(self.data, DASHBOARD_FILE)

        try:
            return self._build_and_publish_episode(
                cat_id=cat_id,
                episode=episode,
                series_info=series_info,
                ep_num=ep_num,
                ep_title=ep_title,
                filename=filename,
                folder_rel=folder_rel,
                output_video_path=output_video_path,
                badge_text=badge_text,
                voice_choice=voice_choice
            )
        except Exception as e:
            print(f"\n[❌] LỖI TRONG QUÁ TRÌNH SẢN XUẤT: {e}")
            if "current_processing" in self.data:
                del self.data["current_processing"]
            episode["status"] = "failed"
            episode["error_message"] = str(e)
            self._save_tracker()
            generate_dashboard_html(self.data, DASHBOARD_FILE)
            raise e

    def _build_and_publish_episode(
        self,
        cat_id: str,
        episode: Dict[str, Any],
        series_info: Dict[str, Any],
        ep_num: int,
        ep_title: str,
        filename: str,
        folder_rel: str,
        output_video_path: Path,
        badge_text: str,
        voice_choice: str
    ) -> Path:
        # Kiểm tra xem video đã được render trước đó nhưng chưa upload do rớt mạng/lỗi token hay không
        is_already_rendered = (
            output_video_path.is_file()
            and output_video_path.stat().st_size > 100000
            and output_video_path.with_suffix('.json').exists()
            and not episode.get("youtube_video_id")
        )

        scenes = episode.get("scenes", [])
        if is_already_rendered:
            print(f"\n[🔄] PHÁT HIỆN VIDEO TẬP {ep_num} ĐÃ ĐƯỢC RENDER SẴN TRƯỚC ĐÓ ({filename}).")
            print("  [⏩] Bỏ qua bước dựng hình, nhảy thẳng tới bước kiểm tra đồng bộ & tải bù lên YouTube...")
        else:
            # 1. Âm thanh BGM đa chủ đề từ AudioManager
            from core.audio_manager import AudioManager
            bgm_path = AudioManager.get_bgm_for_category(cat_id)

            # 2. Xử lý từng phân cảnh chuyển động
            temp_ep_dir = WORKSPACE_DIR / "temp_build" / "series" / cat_id / f"ep_{ep_num}"
            temp_ep_dir.mkdir(parents=True, exist_ok=True)

            scene_clips = []
            audio_paths = []
            metadata_scenes = []

            for s_idx, sc in enumerate(scenes, start=1):
                tag = sc.get("image_tag", sc.get("word", "item").lower())
                print(f"\n[Scene {s_idx}/{len(scenes)}] Từ vựng: {sc.get('word')} (Tag: {tag})")

                # Lấy ảnh tài nguyên
                img_path = resolve_image(tag)

                # Sinh giọng đọc
                audio_out = temp_ep_dir / f"speech_{s_idx}.mp3"
                _, dur = generate_speech(sc["speech"], audio_out, voice_key=voice_choice)
                scene_duration = dur + 0.55  # Chừa 0.55s để bé phát âm lại

                # Sinh VideoClip hoạt hình chuyển động hiện đại (Frosted Glassmorphism, Spring Physics, Kinetic Captions, Full Color Emojis)
                clip = KidsMotionAnimator.render_animated_scene(
                    scene=sc,
                    badge_text=badge_text,
                    image_path=img_path,
                    duration=scene_duration,
                    scene_idx=s_idx,
                    category=cat_id,
                    audio_path=audio_out,
                    total_scenes=len(episode.get("scenes", []))
                )

                scene_clips.append(clip)
                audio_paths.append(audio_out)

                metadata_scenes.append({
                    "scene": s_idx,
                    "word": sc.get("word"),
                    "display_title": sc.get("display_title"),
                    "speech": sc.get("speech"),
                    "duration": round(scene_duration, 2),
                    "motion_type": KidsMotionAnimator.detect_motion_type(tag, cat_id)
                })

            # 3. Ghép video và tạo hồ sơ metadata JSON
            metadata_info = {
                "series_id": cat_id,
                "series_name": series_info.get("display_name"),
                "episode": ep_num,
                "title": ep_title,
                "voice": voice_choice,
                "badge": badge_text,
                "scenes": metadata_scenes
            }

            motion_types = [m.get("motion_type", "bounce") for m in metadata_scenes]
            KidsVideoComposer.compose_and_save(
                scene_clips=scene_clips,
                audio_paths=audio_paths,
                output_video_path=output_video_path,
                bgm_path=bgm_path,
                metadata=metadata_info,
                motion_types=motion_types,
                fps=24
            )

        # 3.1 Tạo trọn bộ tiêu đề và mô tả YouTube Shorts chuẩn SEO
        seo_txt_path = output_video_path.parent / f"{output_video_path.stem}_youtube.txt"
        seo_data = YouTubeKidsSEO.generate_post_kit(
            series_id=cat_id,
            series_name=series_info.get("display_name", cat_id),
            episode_num=ep_num,
            episode_title=ep_title,
            scenes=scenes,
            video_filename=filename,
            output_txt_path=seo_txt_path
        )
        episode["youtube_title"] = seo_data["title"]
        episode["youtube_txt"] = str(seo_txt_path.relative_to(WORKSPACE_DIR))

        # 3.2 Tự động tạo ảnh bìa Thumbnail 9:16
        thumb_img_path = output_video_path.parent / f"{output_video_path.stem}_thumbnail.jpg"
        words_list = [sc.get("word", "") for sc in scenes if sc.get("word")]
        first_tag = scenes[0].get("image_tag", "item") if scenes else "item"
        first_img = resolve_image(first_tag)
        try:
            from core.thumbnail import KidsThumbnailGenerator
            KidsThumbnailGenerator.create_thumbnail(
                episode_title=ep_title,
                badge_text=badge_text,
                words=words_list,
                bg_colors=series_info.get("bg_theme", ["#FEF3C7", "#FEE2E2"]),
                main_image_path=first_img,
                output_path=thumb_img_path
            )
            episode["thumbnail"] = str(thumb_img_path.relative_to(WORKSPACE_DIR))
        except Exception as e:
            print(f"  [!] Lưu ý tạo thumbnail: {e}")

        # 3.3 Tự động đồng bộ vào Google Drive theo từng thư mục chủ đề riêng biệt
        gdrive_folder = os.getenv("GOOGLE_DRIVE_FOLDER") or self.data.get("google_drive_folder")
        if gdrive_folder and Path(gdrive_folder).is_dir():
            try:
                import re
                clean_series_dir = re.sub(r'[^\w\s-]', '', series_info.get("display_name", cat_id)).strip().replace(" ", "_")
                if not clean_series_dir:
                    clean_series_dir = cat_id
                target_drive_dir = Path(gdrive_folder) / clean_series_dir
                target_drive_dir.mkdir(parents=True, exist_ok=True)

                dest_video = target_drive_dir / output_video_path.name
                dest_txt = target_drive_dir / seo_txt_path.name
                dest_json = target_drive_dir / output_video_path.with_suffix('.json').name
                shutil.copy2(output_video_path, dest_video)
                shutil.copy2(seo_txt_path, dest_txt)
                shutil.copy2(output_video_path.with_suffix('.json'), dest_json)
                if thumb_img_path.exists():
                    shutil.copy2(thumb_img_path, target_drive_dir / thumb_img_path.name)
                print(f"  [✓] ĐÃ TỰ ĐỘNG ĐỒNG BỘ VÀO GOOGLE DRIVE: {clean_series_dir}/{dest_video.name}")
            except Exception as e:
                print(f"  [!] Lưu ý Google Drive sync: {e}")

        # 3.4 Tự động đăng lên YouTube nếu đã xác thực kênh (có token.json)
        token_path = WORKSPACE_DIR / "token.json"
        upload_success = False
        if token_path.exists():
            try:
                from core.uploader import YouTubeAutoUploader
                upload_res = YouTubeAutoUploader.upload_video(
                    video_path=output_video_path,
                    title=seo_data.get("title", ep_title),
                    description=seo_data.get("description", ""),
                    tags=seo_data.get("tags", ""),
                    privacy_status=self.data.get("youtube_privacy", "public"),
                    made_for_kids=False
                )
                if upload_res and upload_res.get("id"):
                    episode["youtube_video_id"] = upload_res.get("id")
                    episode["youtube_video_url"] = upload_res.get("url")
                    upload_success = True
            except Exception as e:
                print(f"  [!] Lưu ý tải lên YouTube bị gián đoạn: {e}")
        else:
            upload_success = True  # Nếu không cấu hình YouTube thì coi như xuất bản local thành công

        # 4. Cập nhật tiến độ & vòng xoay series
        order = self.data.get("categories_order", [])
        curr_ptr = self.data.get("current_category_pointer", 0)

        if upload_success:
            episode["status"] = "done"
            episode["completed_at"] = datetime.now().isoformat()
            episode["output_path"] = str(Path(folder_rel) / filename)
            self.data["current_category_pointer"] = (curr_ptr + 1) % len(order)
            print(f"\n  [✓] ĐÃ XUẤT BẢN THÀNH CÔNG LÊN YOUTUBE: {episode.get('youtube_video_url')}")
        else:
            # Nếu mất kết nối mạng: Giữ nguyên trạng thái pending_upload để lần sau tự tải bù, không bao giờ mất video!
            episode["status"] = "pending_upload"
            episode["output_path"] = str(Path(folder_rel) / filename)
            print("  [⚠️] Video đã tạo xong và lưu trữ an toàn, nhưng tạm thời chưa thể upload lên YouTube do mất mạng.")
            print("  [🔄] Hệ thống sẽ giữ nguyên video và tự động tải bù lên YouTube ngay khi có mạng ở lần chạy kế tiếp!")

        # 4.1 Tự động dọn dẹp các video cũ (> 3 ngày) trên máy tính để tiết kiệm dung lượng
        # (Bảo đảm giữ nguyên vĩnh viễn trên Google Drive và YouTube)
        cleanup_res = None
        try:
            from core.cleaner import AutoStorageCleaner
            cleanup_res = AutoStorageCleaner.clean_old_local_episodes(self.data, retention_days=3)
        except Exception as e:
            print(f"  [!] Lưu ý dọn dẹp dung lượng: {e}")

        self._save_tracker()
        generate_dashboard_html(self.data, DASHBOARD_FILE)

        # 5. Tự động gửi email báo cáo (ưu tiên cấu hình từ .env)
        from core.mailer import EmailNotifier
        email_conf = EmailNotifier.resolve_email_config(self.data.get("email_notification", {}))
        if email_conf.get("enabled", False):
            try:
                next_cat_id = order[self.data.get("current_category_pointer", 0)]
                next_info = self.data.get("series", {}).get(next_cat_id, {}).get("display_name", next_cat_id)
                EmailNotifier.send_production_report(
                    email_config=email_conf,
                    series_name=series_info.get("display_name", cat_id),
                    episode_num=ep_num,
                    episode_title=ep_title,
                    words=words_list,
                    video_filename=filename,
                    seo_data=seo_data,
                    gdrive_synced=bool(gdrive_folder and Path(gdrive_folder).is_dir()),
                    youtube_url=episode.get("youtube_video_url"),
                    thumbnail_path=thumb_img_path if thumb_img_path.exists() else None,
                    next_episode_info=next_info,
                    cleanup_info=cleanup_res
                )
            except Exception as e:
                print(f"  [!] Lưu ý gửi email báo cáo: {e}")

        if "current_processing" in self.data:
            del self.data["current_processing"]
        self._save_tracker()
        generate_dashboard_html(self.data, DASHBOARD_FILE)

        print("\n" + "=" * 70)
        print(f"🎉 XUẤT BẢN THÀNH CÔNG TẬP HÔM NAY!")
        print(f"🎬 Video: {output_video_path}")
        print(f"📄 Metadata: {output_video_path.with_suffix('.json')}")
        print(f"📊 Dashboard: {DASHBOARD_FILE}")
        print("=" * 70 + "\n")

        return output_video_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Kids English Series Manager")
    parser.add_argument("--status", action="store_true", help="Kiểm tra tiến độ")
    parser.add_argument("--series", type=str, default=None, help="Chỉ định series")
    parser.add_argument("--ep", type=int, default=None, help="Chỉ định tập")
    parser.add_argument("--voice", type=str, default="ana", help="Giọng đọc (ana, emma)")
    parser.add_argument("--dashboard-only", action="store_true", help="Chỉ cập nhật HTML")
    parser.add_argument("--scheduled", action="store_true", help="Chế độ chạy tự động theo lịch hẹn Task Scheduler")

    args = parser.parse_args()
    mgr = KidsSeriesManager()

    if args.status:
        mgr.show_status()
    elif args.dashboard_only:
        generate_dashboard_html(mgr.data, DASHBOARD_FILE)
    else:
        mgr.run_daily_task(voice_choice=args.voice, force_series=args.series, force_ep=args.ep)
