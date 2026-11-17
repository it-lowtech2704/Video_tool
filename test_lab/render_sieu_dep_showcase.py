# -*- coding: utf-8 -*-
"""
RENDER SHOWCASE CHẤT LƯỢNG CAO MỚI (VIRAL CINEMATIC MOTION)
===========================================================
Sử dụng hình ảnh 3D thật (chất lượng cao), giọng đọc tiếng Việt thật,
kết hợp toàn bộ hiệu ứng đồ họa Viral Shorts 2026:
- 3D Floating Hero Card (Bo góc mềm 32px + bóng đổ 3 tầng + viền phát sáng).
- Phụ đề Alex Hormozi Vàng Neon viền đen dày nổi bật.
- Hạt ánh sáng lơ lửng (Ambient Bokeh Particles).
- Thanh giữ chân người xem (Continuous Retention Bar).
"""

import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from core.universal_composer import UniversalVideoComposer

def render_showcase():
    print("=" * 70)
    print("   🚀 DỰNG VIDEO SHOWCASE CHẤT LƯỢNG CAO VỚI TÀI NGUYÊN THẬT 100% 🚀")
    print("=" * 70)

    # Nạp tài nguyên thật từ dự án
    img_1 = ROOT_DIR / "assets" / "kids" / "astronaut.jpg"
    img_2 = ROOT_DIR / "assets" / "kids" / "airplane.jpg"
    
    voice_1 = ROOT_DIR / "scratch" / "experiments" / "motion_engine_showcase" / "voice_1.mp3"
    voice_2 = ROOT_DIR / "scratch" / "experiments" / "motion_engine_showcase" / "voice_2.mp3"

    # Thư mục tạm copy audio để composer xử lý
    temp_dir = ROOT_DIR / "temp_build" / "ext_temp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    
    import shutil
    shutil.copy(voice_1, temp_dir / "scene_1_audio.mp3")
    shutil.copy(voice_2, temp_dir / "scene_2_audio.mp3")

    scenes = [
        {
            "scene_index": 1,
            "display_title": "BÍ QUYẾT TÀI CHÍNH",
            "voiceover": "Đã bao nhiêu lần bạn bấm chốt đơn trong đêm, rồi hôm sau tự hỏi: Tại sao mình lại mua thứ này?",
            "image_path": str(img_1)
        },
        {
            "scene_index": 2,
            "display_title": "QUY TẮC 24 GIỜ",
            "voiceover": "Để không bao giờ mất tiền oan, hãy áp dụng một bí kíp đơn giản của người giàu: Quy Tắc 24 Giờ!",
            "image_path": str(img_2)
        }
    ]

    out_dir = ROOT_DIR / "output" / "showcase_improved_video"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "demo_universal_viral_shorts.mp4"

    bgm_file = ROOT_DIR / "audio" / "bgm" / "dark_academia_piano.mp3"

    print(f"\n[+] Đang dựng video chuẩn Viral Shorts 9:16 (1080x1920)...")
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
    print(f"🎉 ĐÃ XUẤT XONG VIDEO SHOWCASE CỰC ĐẸP TRONG {elapsed:.1f} GIÂY!")
    print(f"📁 Đường dẫn file: {out_file}")
    print(f"📊 Dung lượng    : {out_file.stat().st_size / (1024*1024):.2f} MB")
    print("=" * 70)

if __name__ == "__main__":
    render_showcase()
