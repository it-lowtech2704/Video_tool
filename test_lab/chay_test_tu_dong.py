# -*- coding: utf-8 -*-
"""
KỊCH BẢN CHẠY TEST TỰ ĐỘNG TOÀN DIỆN
===================================
Tạo 1 video hoàn chỉnh từ A đến Z (hình ảnh, âm thanh, hiệu ứng, phụ đề)
để người dùng kiểm tra trực tiếp hiệu quả và chất lượng đầu ra.
"""

import sys
import time
from pathlib import Path

# Thư mục gốc
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from core.universal_script_generator import UniversalScriptPlanner
from core.universal_composer import UniversalVideoComposer
from core.image_generator import KidsImageAIEngine

def run_automated_test():
    print("=" * 70)
    print("      🚀 BẮT ĐẦU CHẠY THỬ NGHIỆM DỰNG VIDEO THỰC TẾ 🚀")
    print("=" * 70)

    test_topic = "Điều gì sẽ xảy ra nếu Trái Đất bỗng dưng ngừng quay trong 5 giây?"
    print(f"\n[1/3] Chủ đề thử nghiệm: \"{test_topic}\"")
    print("      - Định dạng: Shorts 9:16 (1080x1920)")
    print("      - Giọng đọc : vi-VN-HoaiMyNeural (Nữ Việt Nam)")
    print("      - Nhạc nền  : dark_academia_piano.mp3")

    # 1. Sinh kịch bản
    print("\n[+] Đang sinh kịch bản phân cảnh...")
    script_data = UniversalScriptPlanner.plan_script(
        raw_text=test_topic,
        aspect_ratio="9:16",
        style_key="cinematic",
        language="vi",
        voice_gender="female"
    )

    scenes = script_data.get("scenes", [])
    # Giới hạn 2 phân cảnh để test siêu tốc (trong vòng ~15-20 giây)
    scenes = scenes[:2] if len(scenes) >= 2 else scenes
    print(f"  ✓ Đã lên kịch bản cho {len(scenes)} phân cảnh:")
    for sc in scenes:
        print(f"    * Cảnh {sc.get('scene_index')}: \"{sc.get('display_title')}\"")
        print(f"      - Lời thoại: {sc.get('voiceover')}")

    # 2. Chuẩn bị hình ảnh
    print("\n[2/3] Đang chuẩn bị hình ảnh trực quan cho từng cảnh...")
    test_img_dir = ROOT_DIR / "temp_build" / "test_run_images"
    test_img_dir.mkdir(parents=True, exist_ok=True)

    scenes_ready = []
    for sc in scenes:
        idx = sc.get("scene_index", 1)
        img_file = test_img_dir / f"test_scene_{idx}.png"

        # Thử gọi AI tạo ảnh hoặc tạo ảnh mẫu trực quan
        success = KidsImageAIEngine.generate_image(
            subject=sc.get("display_title", "Universe"),
            output_path=img_file,
            custom_prompt=sc.get("image_prompt"),
            aspect_ratio="9:16"
        )

        if not success or not img_file.is_file():
            # Tạo ảnh visual nghệ thuật 9:16
            from PIL import Image, ImageDraw
            w, h = (1080, 1920)
            im = Image.new("RGB", (w, h), (15, 23, 42))
            draw = ImageDraw.Draw(im)
            font = UniversalVideoComposer._get_font(46, bold=True)
            txt = sc.get("display_title", f"Phân Cảnh {idx}")
            bbox = draw.textbbox((0, 0), txt, font=font)
            tw = bbox[2] - bbox[0]
            # Vẽ hình minh họa
            draw.rounded_rectangle([100, 400, 980, 1280], radius=32, fill=(30, 41, 59), outline=(56, 189, 248), width=3)
            draw.ellipse([440, 740, 640, 940], fill=(245, 158, 11))
            draw.text(((w - tw) // 2, 810), "🌍", font=font)
            draw.text(((w - tw) // 2, 1050), txt, font=font, fill=(255, 255, 255))
            im.save(img_file)

        scenes_ready.append({
            "scene_index": idx,
            "display_title": sc.get("display_title", ""),
            "voiceover": sc.get("voiceover", ""),
            "image_path": str(img_file)
        })

    # 3. Biên tập & xuất video MP4
    print("\n[3/3] Đang biên tập hoạt họa Ken Burns, lồng giọng đọc và hòa âm...")
    out_dir = ROOT_DIR / "output" / "test_tu_dong"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "demo_test_video.mp4"

    bgm_file = ROOT_DIR / "audio" / "bgm" / "dark_academia_piano.mp3"

    start_t = time.time()
    UniversalVideoComposer.compose_video(
        scenes=scenes_ready,
        aspect_ratio="9:16",
        voice_id="vi-VN-HoaiMyNeural",
        output_file=out_file,
        bgm_path=bgm_file if bgm_file.is_file() else None,
        progress_callback=lambda pct, msg: print(f"      [{pct}%] {msg}")
    )
    duration = time.time() - start_t

    print("\n" + "=" * 70)
    print(f"🎉 TEST HOÀN TẤT THÀNH CÔNG TRONG {duration:.1f} GIÂY!")
    print(f"📁 Video thành phẩm: {out_file}")
    print(f"📊 Dung lượng file : {out_file.stat().st_size / (1024*1024):.2f} MB")
    print("=" * 70)

if __name__ == "__main__":
    run_automated_test()
