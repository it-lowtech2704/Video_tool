# -*- coding: utf-8 -*-
"""
TOOL TEST NHANH CÁC CHỦ ĐỀ VIDEO ĐỘC LẠ
======================================
Dành riêng để bạn thử nghiệm các ý tưởng kịch bản & phong cách video kỳ lạ,
hấp dẫn, không đụng hàng (Khoa học bí ẩn, thuyết âm mưu, meme, kinh dị hài hước).
"""

import sys
import time
from pathlib import Path

# Đảm bảo import được module trong core (thư mục gốc dự án)
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from core.universal_script_generator import UniversalScriptPlanner
from core.universal_composer import UniversalVideoComposer
from core.image_generator import KidsImageAIEngine

MAU_CHỦ_ĐỀ_ĐỘC_LẠ = [
    {
        "id": 1,
        "name": "🌌 Khoa học kỳ bí: 'Nếu Trái Đất bỗng dưng ngừng quay trong 5 giây?'",
        "topic": "Điều gì sẽ xảy ra nếu Trái Đất đột ngột ngừng quay trong đúng 5 giây rồi quay tiếp? Mọi thứ sẽ bị thổi bay với vận tốc 1600km/h!",
        "style": "cinematic",
        "ratio": "9:16",
        "voice": "vi-VN-NamMinhNeural",
        "bgm": "dark_academia_piano.mp3"
    },
    {
        "id": 2,
        "name": "🧬 Sinh học quái đản: 'Loài nấm Zombie biến kiến thành xác sống'",
        "topic": "Ký sinh trùng nấm Cordyceps có khả năng thao túng não bộ của loài kiến, biến chúng thành xác sống leo lên ngọn cây rồi nổ tung bào tử.",
        "style": "cyberpunk",
        "ratio": "9:16",
        "voice": "vi-VN-HoaiMyNeural",
        "bgm": "chopin_nocturne_55.ogg"
    },
    {
        "id": 3,
        "name": "😹 Meme vô lý: 'Khi loài Mèo bí mật thống trị vũ trụ và lập ra Liên Hợp Quốc Mèo'",
        "topic": "Con người tưởng mình là chủ, nhưng thực chất loài mèo là sinh vật ngoài hành tinh đang quan sát chúng ta qua camera giấu kín trong cục len.",
        "style": "pixar",
        "ratio": "9:16",
        "voice": "en-US-AnaNeural",
        "bgm": "bgm_animals_farm.mp3"
    },
    {
        "id": 4,
        "name": "⏳ Nghịch lý thời gian: 'Nếu bạn quay về quá khứ và lỡ giẫm bẹp một con bướm?'",
        "topic": "Hiệu ứng cánh bướm: Một thay đổi cực nhỏ ở kỷ Phấn Trắng có thể khiến con người hiện đại mọc thêm một cái đuôi!",
        "style": "cinematic",
        "ratio": "16:9",
        "voice": "vi-VN-NamMinhNeural",
        "bgm": "beethoven_moonlight.ogg"
    }
]


def run_test():
    print("\n" + "="*70)
    print("      🎬 CHƯƠNG TRÌNH TEST NHANH CÁC DÒNG VIDEO ĐỘC LẠ 🎬")
    print("="*70)
    print("Hãy chọn một chủ đề 'lạ lạ' bên dưới để hệ thống tự động lên kịch bản & dựng:")
    print()
    for item in MAU_CHỦ_ĐỀ_ĐỘC_LẠ:
        print(f"  [{item['id']}] {item['name']}")
    print("  [5] ✍️  Tự nhập ý tưởng 'dị' của riêng bạn")
    print("  [0] 🚪 Thoát")
    print("="*70)

    try:
        choice = input("\n👉 Nhập lựa chọn của bạn (1-5): ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\nĐã hủy.")
        return

    if choice == "0":
        return

    selected_item = None
    if choice in ("1", "2", "3", "4"):
        idx = int(choice) - 1
        selected_item = MAU_CHỦ_ĐỀ_ĐỘC_LẠ[idx]
    elif choice == "5":
        user_text = input("\n👉 Nhập nội dung/ý tưởng bạn muốn test: ").strip()
        if not user_text:
            print("Nội dung trống, dừng test.")
            return
        selected_item = {
            "name": f"Tùy chọn: {user_text[:30]}",
            "topic": user_text,
            "style": "cinematic",
            "ratio": "9:16",
            "voice": "vi-VN-HoaiMyNeural",
            "bgm": "bgm_animals_farm.mp3"
        }
    else:
        print("Lựa chọn không hợp lệ.")
        return

    print(f"\n[+] Đang xử lý chủ đề: {selected_item['name']}")
    print(f"    - Tỉ lệ: {selected_item['ratio']}")
    print(f"    - Phong cách: {selected_item['style']}")
    print(f"    - Giọng đọc: {selected_item['voice']}")

    # 1. Sinh kịch bản
    print("\n[BƯỚC 1/3] Đang gọi AI phân tích & viết kịch bản phân cảnh...")
    script_data = UniversalScriptPlanner.plan_script(
        raw_text=selected_item["topic"],
        aspect_ratio=selected_item["ratio"],
        style_key=selected_item["style"],
        language="vi" if "vi-VN" in selected_item["voice"] else "en",
        voice_gender="male" if "Nam" in selected_item["voice"] else "female"
    )

    scenes = script_data.get("scenes", [])
    print(f"  [✓] Đã tạo thành công {len(scenes)} phân cảnh:")
    for sc in scenes:
        print(f"      - Cảnh {sc.get('scene_index')}: \"{sc.get('display_title')}\"")
        print(f"        Lời thoại: {sc.get('voiceover')[:60]}...")
        print(f"        Prompt ảnh: {sc.get('image_prompt')[:70]}...")

    # 2. Chuẩn bị ảnh
    print("\n[BƯỚC 2/3] Đang tạo hình ảnh AI cho từng cảnh...")
    temp_img_dir = ROOT_DIR / "temp_build" / "test_doc_la_images"
    temp_img_dir.mkdir(parents=True, exist_ok=True)

    scenes_ready = []
    for sc in scenes:
        idx = sc.get("scene_index", 1)
        img_file = temp_img_dir / f"test_sc_{idx}.png"
        
        # Thử vẽ ảnh AI
        success = KidsImageAIEngine.generate_image(
            subject=sc.get("display_title", "Scene"),
            output_path=img_file,
            custom_prompt=sc.get("image_prompt"),
            aspect_ratio=selected_item["ratio"]
        )

        if not success or not img_file.is_file():
            # Fallback tạo ảnh placeholder nghệ thuật
            from PIL import Image, ImageDraw
            w, h = (1080, 1920) if selected_item["ratio"] == "9:16" else (1920, 1080)
            im = Image.new("RGB", (w, h), (15, 23, 42))
            d = ImageDraw.Draw(im)
            font = UniversalVideoComposer._get_font(42, bold=True)
            txt = f"Cảnh {idx}: {sc.get('display_title')}"
            bbox = d.textbbox((0, 0), txt, font=font)
            d.text(((w - (bbox[2] - bbox[0])) // 2, h // 2), txt, font=font, fill=(251, 191, 36))
            im.save(img_file)

        scenes_ready.append({
            "scene_index": idx,
            "display_title": sc.get("display_title", ""),
            "voiceover": sc.get("voiceover", ""),
            "image_path": str(img_file)
        })

    # 3. Dựng video
    print("\n[BƯỚC 3/3] Đang biên tập video, lồng tiếng và hòa âm...")
    out_dir = ROOT_DIR / "output" / "video_doc_la_tests"
    out_dir.mkdir(parents=True, exist_ok=True)

    timestamp = time.strftime("%Y%m%d_%H%M%S")
    out_file = out_dir / f"test_doc_la_{timestamp}.mp4"

    bgm_path = ROOT_DIR / "audio" / "bgm" / selected_item.get("bgm", "bgm_animals_farm.mp3")

    UniversalVideoComposer.compose_video(
        scenes=scenes_ready,
        aspect_ratio=selected_item["ratio"],
        voice_id=selected_item["voice"],
        output_file=out_file,
        bgm_path=bgm_path if bgm_path.is_file() else None
    )

    print("\n" + "="*70)
    print(f"🎉 XUẤT VIDEO HOÀN TẤT THÀNH CÔNG!")
    print(f"📁 Đường dẫn file: {out_file}")
    print("="*70)

    # Mở thư mục chứa video
    try:
        import subprocess
        subprocess.Popen(["explorer", "/select,", str(out_file)])
    except Exception:
        pass


if __name__ == "__main__":
    run_test()
