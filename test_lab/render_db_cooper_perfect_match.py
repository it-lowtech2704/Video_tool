# -*- coding: utf-8 -*-
"""
RENDER VIDEO TEST ĐỒNG NHẤT 100% (CONTENT - VISUAL ALIGNMENT)
=============================================================
Chủ đề: Bí Ẩn Vụ Không Tặc Thế Kỷ D.B. Cooper
- Cảnh 1: Nói về Dan Cooper đeo kính đen -> Hình ảnh: Phác thảo chân dung FBI Dan Cooper (cooper_sketch_a.jpg).
- Cảnh 2: Nói về khống chế máy bay Boeing 727 -> Hình ảnh: Chiếc máy bay Boeing 727 (boeing_727.jpg).
- Lồng tiếng Việt truyền cảm + Nhạc nền Dark Academia Piano.
"""

import sys
import time
import shutil
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from core.universal_composer import UniversalVideoComposer

def render_perfect_match():
    print("=" * 70)
    print("   🎬 DỰNG VIDEO CHUẨN ĐỒNG NHẤT 100% HÌNH ẢNH & NỘI DUNG THOẠI 🎬")
    print("=" * 70)

    demo_dir = ROOT_DIR / "scratch" / "experiments" / "storytelling_demo"

    # Hình ảnh tương ứng 100% với lời thoại
    img_1 = demo_dir / "cooper_sketch_a.jpg"  # Chân dung Dan Cooper đeo kính đen
    img_2 = demo_dir / "boeing_727.jpg"       # Chiếc máy bay Boeing 727

    # File âm thanh giọng đọc tiếng Việt khớp từng câu
    voice_1 = demo_dir / "db_voice_1.mp3"
    voice_2 = demo_dir / "db_voice_2.mp3"

    # Chuẩn bị file audio vào temp để composer xử lý
    temp_dir = ROOT_DIR / "temp_build" / "ext_temp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy(voice_1, temp_dir / "scene_1_audio.mp3")
    shutil.copy(voice_2, temp_dir / "scene_2_audio.mp3")

    scenes = [
        {
            "scene_index": 1,
            "display_title": "DAN COOPER LÀ AI?",
            "voiceover": "Năm 1971, người đàn ông bí ẩn đeo kính râm đen mang theo vali chứa bom, cướp 200.000 đô la rồi biến mất vĩnh viễn!",
            "image_path": str(img_1)
        },
        {
            "scene_index": 2,
            "display_title": "CHUYẾN BAY BOEING 727",
            "voiceover": "Hắn khống chế chiếc Boeing 727, đòi 4 chiếc dù rồi nhảy vào màn đêm bão tuyết âm 57 độ C!",
            "image_path": str(img_2)
        }
    ]

    out_dir = ROOT_DIR / "output" / "showcase_improved_video"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "db_cooper_perfect_match_shorts.mp4"

    bgm_file = ROOT_DIR / "audio" / "bgm" / "dark_academia_piano.mp3"

    print("\n[+] Bắt đầu dựng video Shorts 9:16 (1080x1920)...")
    start_t = time.time()

    UniversalVideoComposer.compose_video(
        scenes=scenes,
        aspect_ratio="9:16",
        voice_id="vi-VN-NamMinhNeural",
        output_file=out_file,
        bgm_path=bgm_file if bgm_file.is_file() else None,
        progress_callback=lambda pct, msg: print(f"      [{pct}%] {msg}")
    )

    elapsed = time.time() - start_t
    print("\n" + "=" * 70)
    print(f"🎉 XUẤT VIDEO HOÀN HẢO THÀNH CÔNG TRONG {elapsed:.1f} GIÂY!")
    print(f"📁 Video: {out_file}")
    print(f"📊 Dung lượng: {out_file.stat().st_size / (1024*1024):.2f} MB")
    print("=" * 70)

if __name__ == "__main__":
    render_perfect_match()
