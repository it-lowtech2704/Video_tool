# -*- coding: utf-8 -*-
"""
RENDER TEST VIDEO: Kiểm thử thực tế các tính năng vừa nâng cấp & sửa lỗi:
1. Sửa hạt sạn tràn chữ: CEMENT MIXER hiển thị căn giữa, đẹp mắt, không tràn viền.
2. Sửa hạt sạn đếm số: SEVEN hiển thị đúng 7 con bướm kèm huy hiệu số 1..7.
3. Hiệu ứng lò xo Remotion Spring physics, âm thanh SFX đồng bộ, chuẩn EBU R128.
"""

import os
import sys
import time
from pathlib import Path

# Đảm bảo in tiếng Việt có dấu
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

try:
    from moviepy import AudioFileClip
except ImportError:
    from moviepy.editor import AudioFileClip

from core.animator import KidsMotionAnimator
from core.composer import KidsVideoComposer


def main():
    print("=" * 70)
    print("   🎬 BẮT ĐẦU DỰNG VIDEO TEST KIỂM THỬ (CEMENT MIXER & SEVEN BUTTERFLIES)")
    print("=" * 70)

    voice_1 = ROOT_DIR / "scratch" / "test_voice_gen" / "voice_cement_mixer.mp3"
    voice_2 = ROOT_DIR / "scratch" / "test_voice_gen" / "voice_seven_butterflies.mp3"

    clip1_audio = AudioFileClip(str(voice_1))
    dur1 = max(4.0, clip1_audio.duration + 0.8)
    clip1_audio.close()

    clip2_audio = AudioFileClip(str(voice_2))
    dur2 = max(4.0, clip2_audio.duration + 0.8)
    clip2_audio.close()

    print(f"[+] Thời lượng Phân cảnh 1 (Cement Mixer) : {dur1:.2f} giây")
    print(f"[+] Thời lượng Phân cảnh 2 (7 Butterflies): {dur2:.2f} giây")

    # Phân cảnh 1: CEMENT MIXER (Kiểm thử chống tràn chữ ngang)
    sc1 = {
        "number": "1",
        "word": "CEMENT MIXER",
        "display_title": "CEMENT MIXER",
        "display_sub": "A Cement Mixer",
        "speech": "Round and round! A cement mixer! Spinning a colorful mixing drum to build houses! So cool!",
        "image_tag": "cement_mixer"
    }

    # Phân cảnh 2: SEVEN BUTTERFLIES (Kiểm thử bộ máy đếm số 7 vật thể)
    sc2 = {
        "number": "2",
        "word": "SEVEN",
        "display_title": "SEVEN BUTTERFLIES",
        "display_sub": "Seven Butterflies",
        "speech": "Can you count with me? Seven colorful butterflies fluttering in the sky! Look at them fly!",
        "image_tag": "butterfly",
        "count": 7
    }

    img1 = ROOT_DIR / "assets" / "kids" / "cement_mixer.jpg"
    img2 = ROOT_DIR / "assets" / "kids" / "butterfly.jpg"

    print("\n[+] Đang tạo phân cảnh hoạt hình 1 (CEMENT MIXER)...")
    clip_1 = KidsMotionAnimator.render_animated_scene(
        scene=sc1,
        badge_text="⭐ VEHICLES FOR KIDS ⭐",
        image_path=img1,
        duration=dur1,
        scene_idx=1,
        category="vehicles",
        width=1080,
        height=1920,
        audio_path=voice_1,
        total_scenes=2
    )

    print("[+] Đang tạo phân cảnh hoạt hình 2 (SEVEN BUTTERFLIES - 7 vật thể)...")
    clip_2 = KidsMotionAnimator.render_animated_scene(
        scene=sc2,
        badge_text="⭐ LET'S COUNT 1 TO 10 ⭐",
        image_path=img2,
        duration=dur2,
        scene_idx=2,
        category="numbers",
        width=1080,
        height=1920,
        audio_path=voice_2,
        total_scenes=2
    )

    out_dir = ROOT_DIR / "output" / "showcase_improved_video"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "test_fixed_features.mp4"

    bgm_path = ROOT_DIR / "audio" / "bgm" / "bgm_carefree_ukulele.mp3"

    metadata = {
        "scenes": [sc1, sc2]
    }

    start_t = time.time()
    KidsVideoComposer.compose_and_save(
        scene_clips=[clip_1, clip_2],
        audio_paths=[voice_1, voice_2],
        output_video_path=out_file,
        bgm_path=bgm_path if bgm_path.is_file() else None,
        metadata=metadata,
        motion_types=["bounce", "float"],
        fps=24
    )

    elapsed = time.time() - start_t
    print("\n" + "=" * 70)
    print(f"🎉 ĐÃ XUẤT XONG VIDEO TEST TRONG {elapsed:.1f} GIÂY!")
    print(f"📁 Video lưu tại: {out_file}")
    if out_file.exists():
        size_mb = out_file.stat().st_size / (1024 * 1024)
        print(f"📊 Dung lượng    : {size_mb:.2f} MB")
    print("=" * 70)


if __name__ == "__main__":
    main()
