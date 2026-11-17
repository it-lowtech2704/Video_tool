# -*- coding: utf-8 -*-
"""
ANIMATOR ENGINE: Modern Viral 3D Pixar Motion & Kinetic Typography for Kids
===========================================================================
Bộ máy biên tập hoạt họa chuẩn xu hướng TikTok / Reels / Shorts 2026:
1. Cinematic Frosted Blur Background (Nền kính mờ điện ảnh 42px trích xuất từ nhân vật 3D).
2. Floating Ambient Bokeh Particles (Hạt ánh sáng lơ lửng chuyển động mềm mại).
3. Continuous Retention Progress Bar (Thanh giữ chân người xem gradient vàng-cam liên hoàn suốt các phân cảnh).
4. Top Badge Frosted Glassmorphism với Full Color Emojis / Icons (Sử dụng Segoe UI Emoji với embedded_color).
5. Elastic Spring Damped Physics (Thẻ 3D bung nảy lò xo tự nhiên, bóng đổ đa tầng và nhịp thở lơ lửng).
6. Alex Hormozi / TikTok Kinetic Phonics Subtitles (Phụ đề nảy chữ Vàng Neon #FFE600 đồng bộ Whisper).
"""

import math
import random
import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

try:
    from moviepy import VideoClip
except ImportError:
    from moviepy.editor import VideoClip

from core import ASSETS_DIR
from core.motion_engine import Spring, Easing, interpolate


class CharacterStickerResolver:
    """Nạp hình ảnh nhân vật chất lượng cao chuẩn 3D Pixar từ ASSETS_DIR."""

    @classmethod
    def get_character_frames(cls, tag: str) -> List[Image.Image]:
        tag_clean = str(tag).lower().strip()
        img_path = ASSETS_DIR / f"{tag_clean}.jpg"
        if img_path.is_file() and img_path.stat().st_size > 10000:
            return [Image.open(img_path).convert("RGBA")]

        # Tìm kiếm không phân biệt đuôi png
        png_path = ASSETS_DIR / f"{tag_clean}.png"
        if png_path.is_file():
            return [Image.open(png_path).convert("RGBA")]

        # Fallback tạo thẻ tròn
        fallback_im = Image.new("RGBA", (400, 400), (0, 0, 0, 0))
        d = ImageDraw.Draw(fallback_im)
        d.ellipse([30, 30, 370, 370], fill=(251, 146, 60, 255))
        return [fallback_im]


class KidsMotionAnimator:
    """Bộ dựng hoạt họa hiện đại chuẩn Shorts Viral."""

    @staticmethod
    def _get_font(font_names: List[str], size: int) -> ImageFont.FreeTypeFont:
        font_dir = Path("C:/Windows/Fonts")
        for name in font_names:
            p = font_dir / name
            if p.exists():
                try:
                    return ImageFont.truetype(str(p), size)
                except Exception:
                    pass
        return ImageFont.load_default()

    @classmethod
    def _get_emoji_font(cls, size: int) -> ImageFont.FreeTypeFont:
        """Nạp font hỗ trợ đầy đủ Emojis & Biểu tượng màu sắc trên Windows."""
        p = Path("C:/Windows/Fonts/seguiemj.ttf")
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size)
            except Exception:
                pass
        return cls._get_font(["segoeuib.ttf", "arialbd.ttf"], size)

    @staticmethod
    def clean_text(t: str) -> str:
        return re.sub(r'[^\w\s\d\?\!\,\.\:\-]', '', str(t)).strip()

    @classmethod
    def parse_phonics_tokens(cls, title_text: str) -> List[Dict[str, Any]]:
        """Phân tách display_title thành các token phonics (bảo toàn tương thích với whisper_aligner)."""
        clean = cls.clean_text(title_text)
        if re.search(r'[\-\:\•]', clean) or " " in clean:
            parts = re.split(r'(\s*[\-\:\•]\s*|\s+)', clean)
            tokens = []
            for part in parts:
                if not part:
                    continue
                is_separator = bool(re.match(r'^\s*[\-\:\•]\s*$', part) or re.match(r'^\s+$', part))
                tokens.append({"text": part, "is_word": not is_separator})
            return tokens
        else:
            return [{"text": ch, "is_word": True} for ch in clean]

    @classmethod
    def prepare_phonics_layout(cls, tokens: List[Dict[str, Any]], max_width: int = 900, base_font_size: int = 82) -> Dict[str, Any]:
        """Tính toán kích thước layout cho tiêu đề."""
        font = cls._get_font(["segoeuib.ttf", "arialbd.ttf"], base_font_size)
        dummy = Image.new("RGBA", (10, 10))
        d = ImageDraw.Draw(dummy)

        token_widths = []
        for tok in tokens:
            bbox = d.textbbox((0, 0), tok["text"], font=font)
            w = bbox[2] - bbox[0]
            extra_padding = 10 if tok["is_word"] else 4
            token_widths.append(w + extra_padding)

        total_w = sum(token_widths)
        if total_w > max_width and base_font_size > 36:
            scale = max_width / total_w
            return cls.prepare_phonics_layout(tokens, max_width, int(base_font_size * scale))

        font_boosted = cls._get_font(["segoeuib.ttf", "arialbd.ttf"], int(base_font_size * 1.20))
        word_indices = [i for i, tok in enumerate(tokens) if tok["is_word"]]

        return {
            "tokens": tokens,
            "token_widths": token_widths,
            "total_width": total_w,
            "font": font,
            "font_boosted": font_boosted,
            "word_indices": word_indices,
            "base_size": base_font_size
        }

    @classmethod
    def detect_motion_type(cls, tag: str, category: str = "") -> str:
        tag = tag.lower().strip()
        cat = category.lower().strip()
        if any(v in tag for v in ["car", "bus", "train", "bicycle", "firefighter", "police", "tractor", "scooter", "taxi", "motorcycle"]) or "vehicle" in cat:
            return "drive"
        if any(s in tag for s in ["duck", "ducks", "dolphin", "fish", "starfish", "turtle", "submarine"]):
            return "swim"
        if any(a in tag for a in ["cat", "dog", "cow", "lion", "monkey", "zebra", "elephant", "tiger", "bear", "fox"]):
            return "hop"
        return "float"

    NUMBER_WORD_MAP = {
        "ONE": 1, "TWO": 2, "THREE": 3, "FOUR": 4, "FIVE": 5,
        "SIX": 6, "SEVEN": 7, "EIGHT": 8, "NINE": 9, "TEN": 10
    }

    @classmethod
    def detect_counting_target(cls, scene: Dict[str, Any], category: str = "", badge_text: str = "") -> int:
        """Nhận diện chính xác số lượng vật thể cần đếm (1..10) cho chủ đề Numbers / Counting."""
        if "count" in scene and isinstance(scene["count"], int) and 1 <= scene["count"] <= 10:
            return scene["count"]

        cat = str(category).lower().strip()
        badge = str(badge_text).lower().strip()
        is_counting = ("number" in cat) or ("count" in cat) or ("count" in badge)

        word = str(scene.get("word", "")).upper().strip()
        title = str(scene.get("display_title", "")).upper().strip()
        sub = str(scene.get("display_sub", "")).upper().strip()

        if word in cls.NUMBER_WORD_MAP:
            return cls.NUMBER_WORD_MAP[word]
        if word.isdigit() and 1 <= int(word) <= 10:
            return int(word)

        if is_counting:
            for k, v in cls.NUMBER_WORD_MAP.items():
                if re.search(rf"\b{k}\b", title) or re.search(rf"\b{k}\b", sub):
                    return v
            m = re.search(r"\b([1-9]|10)\b", title + " " + sub)
            if m:
                return int(m.group(1))
        return 1

    @classmethod
    def get_counting_grid_positions(cls, count: int, card_w: int, card_h: int) -> List[Tuple[int, int, int]]:
        """Tính toán tọa độ và kích thước cân đối nhất cho N vật thể trong thẻ card."""
        positions = []
        if count <= 1:
            positions.append((card_w // 2, card_h // 2, int(card_w * 0.85)))
        elif count == 2:
            item_size = int(card_w * 0.44)
            positions.append((int(card_w * 0.28), card_h // 2, item_size))
            positions.append((int(card_w * 0.72), card_h // 2, item_size))
        elif count == 3:
            item_size = int(card_w * 0.38)
            positions.append((card_w // 2, int(card_h * 0.30), item_size))
            positions.append((int(card_w * 0.28), int(card_h * 0.70), item_size))
            positions.append((int(card_w * 0.72), int(card_h * 0.70), item_size))
        elif count == 4:
            item_size = int(card_w * 0.35)
            for row in [0.30, 0.70]:
                for col in [0.28, 0.72]:
                    positions.append((int(card_w * col), int(card_h * row), item_size))
        elif count == 5:
            item_size = int(card_w * 0.30)
            positions.append((int(card_w * 0.32), int(card_h * 0.30), item_size))
            positions.append((int(card_w * 0.68), int(card_h * 0.30), item_size))
            positions.append((int(card_w * 0.20), int(card_h * 0.70), item_size))
            positions.append((int(card_w * 0.50), int(card_h * 0.70), item_size))
            positions.append((int(card_w * 0.80), int(card_h * 0.70), item_size))
        elif count == 6:
            item_size = int(card_w * 0.28)
            for row in [0.30, 0.70]:
                for col in [0.20, 0.50, 0.80]:
                    positions.append((int(card_w * col), int(card_h * row), item_size))
        elif count == 7:
            item_size = int(card_w * 0.28)
            positions.append((int(card_w * 0.32), int(card_h * 0.22), item_size))
            positions.append((int(card_w * 0.68), int(card_h * 0.22), item_size))
            positions.append((int(card_w * 0.20), int(card_h * 0.50), item_size))
            positions.append((int(card_w * 0.50), int(card_h * 0.50), item_size))
            positions.append((int(card_w * 0.80), int(card_h * 0.50), item_size))
            positions.append((int(card_w * 0.32), int(card_h * 0.78), item_size))
            positions.append((int(card_w * 0.68), int(card_h * 0.78), item_size))
        elif count == 8:
            item_size = int(card_w * 0.24)
            for row in [0.33, 0.67]:
                for col in [0.16, 0.38, 0.62, 0.84]:
                    positions.append((int(card_w * col), int(card_h * row), item_size))
        elif count == 9:
            item_size = int(card_w * 0.24)
            for row in [0.22, 0.50, 0.78]:
                for col in [0.22, 0.50, 0.78]:
                    positions.append((int(card_w * col), int(card_h * row), item_size))
        elif count >= 10:
            item_size = int(card_w * 0.21)
            for row in [0.33, 0.67]:
                for col in [0.12, 0.31, 0.50, 0.69, 0.88]:
                    positions.append((int(card_w * col), int(card_h * row), item_size))
        return positions

    @classmethod
    def create_frosted_background(cls, image_path: Path, width: int = 1080, height: int = 1920) -> Image.Image:
        """Tạo nền kính mờ điện ảnh sâu thẳm từ ảnh 3D nhân vật."""
        if image_path.is_file():
            try:
                hero_raw = Image.open(image_path).convert("RGBA")
                hw, hh = hero_raw.size
                ratio = max(width / hw, height / hh)
                nw, nh = int(hw * ratio), int(hh * ratio)
                bg_scaled = hero_raw.resize((nw, nh), Image.Resampling.LANCZOS)
                left = (nw - width) // 2
                top = (nh - height) // 2
                bg_cropped = bg_scaled.crop((left, top, left + width, top + height))
                bg_blurred = bg_cropped.filter(ImageFilter.GaussianBlur(radius=42))
                dark_overlay = Image.new("RGBA", (width, height), (15, 23, 42, 115))
                bg_blurred.paste(dark_overlay, (0, 0), dark_overlay)
                return bg_blurred
            except Exception:
                pass

        # Fallback nền mờ gradient pastel sang trọng
        bg = Image.new("RGBA", (width, height), (30, 41, 59, 255))
        d = ImageDraw.Draw(bg)
        for y in range(height):
            ratio = y / height
            r = int(24 + 16 * ratio)
            g = int(32 + 20 * ratio)
            b = int(48 + 32 * ratio)
            d.line([(0, y), (width, y)], fill=(r, g, b, 255))
        return bg

    @classmethod
    def clean_display_title(cls, raw_title: str, word: str = "") -> str:
        """
        Chuẩn hóa tiêu đề chính để không bao giờ bị lặp từ kỳ cục hoặc tràn viền màn hình:
        - Xóa bỏ việc lặp cả từ đánh vần và từ gốc (vd 'C - E - M - E - N - T : CEMENT MIXER' -> 'CEMENT MIXER').
        - Với từ dài (> 4 ký tự) hoặc từ có khoảng trắng: chỉ hiển thị từ gốc viết hoa rõ ràng.
        - Với từ ngắn (<= 4 ký tự, vd CAT, DOG, BUS): hiển thị dạng 'C - A - T : CAT' hoặc từ gốc.
        - Loại bỏ gạch nối rác ' -   - ' sinh ra khi split ký tự có dấu cách.
        """
        raw = str(raw_title or "").strip()
        w = str(word or "").strip().upper()
        if not raw:
            return w

        # Nếu có dấu hai chấm ':'
        if ":" in raw:
            parts = [p.strip() for p in raw.split(":", 1)]
            left, right = parts[0], parts[1]
            left_clean = "".join(c for c in left if c.isalnum()).upper()
            right_clean = "".join(c for c in right if c.isalnum()).upper()

            # Nếu cả 2 vế là cùng 1 từ (một vế đánh vần, một vế từ gốc)
            if left_clean == right_clean or (w and left_clean == "".join(c for c in w if c.isalnum())):
                if len(right_clean) > 4 or " " in w or " " in right:
                    return w if w else right.upper()
                else:
                    clean_left = " - ".join(list(right_clean))
                    return f"{clean_left} : {right_clean}"

        # Nếu có gạch nối rác giữa các từ
        if " -   - " in raw or " - - " in raw:
            return w if w else raw.replace(" -   - ", " ").replace(" - - ", " ")

        # Nếu là chuỗi đánh vần từ dài đơn độc (vd 'W - A - T - E - R - M - E - L - O - N')
        if " - " in raw:
            compact = "".join(c for c in raw if c.isalnum()).upper()
            if len(compact) > 4 or " " in w:
                return w if w else compact

        # Chuẩn hóa khoảng trắng
        clean_res = " ".join(raw.split()).upper()
        return clean_res if clean_res else w

    @classmethod
    def render_animated_scene(
        cls,
        scene: Dict[str, Any],
        badge_text: str,
        image_path: Path,
        duration: float,
        scene_idx: int = 1,
        category: str = "",
        width: int = 1080,
        height: int = 1920,
        audio_path: Optional[Path] = None,
        total_scenes: int = 4
    ) -> VideoClip:
        """Dựng một phân cảnh video chất lượng cao với đồ họa hiện đại và nảy chữ kinetic."""

        # 1. Nền kính mờ điện ảnh
        tag = scene.get("image_tag", scene.get("word", "item").lower())
        char_raw_frames = CharacterStickerResolver.get_character_frames(tag)
        hero_img = char_raw_frames[0] if char_raw_frames else Image.new("RGBA", (500, 500), (255, 255, 255))

        bg_blurred = cls.create_frosted_background(image_path, width, height)

        # 2. Bóc tách mốc thời gian từng từ bằng Whisper CPU để làm chữ nảy
        words_data = []
        speech_text = scene.get("speech", scene.get("display_sub", ""))
        v_audio = audio_path or scene.get("audio_path")
        if v_audio and Path(v_audio).is_file():
            try:
                from core.whisper_aligner import WhisperPhonicsAligner
                words_data = WhisperPhonicsAligner.align_audio_words(Path(v_audio), prompt_text=speech_text)
            except Exception:
                words_data = []

        if not words_data and speech_text:
            w_list = [w.strip(".,!?:;") for w in speech_text.split() if w.strip(".,!?:;")]
            slot = duration / max(1, len(w_list))
            words_data = [{"word": w, "start": i * slot, "end": (i + 1) * slot} for i, w in enumerate(w_list)]

        for i, w in enumerate(words_data):
            w["global_idx"] = i

        # 3. Chuẩn bị Fonts
        cap_font_normal = cls._get_font(["segoeuib.ttf", "arialbd.ttf"], 56)
        cap_font_active = cls._get_font(["segoeuib.ttf", "arialbd.ttf"], 70)
        # Font hỗ trợ Full Color Emojis / Icons
        badge_font = cls._get_emoji_font(42)

        # Tiêu đề chính (Phonics heading) - Tự động làm sạch chống tràn chữ
        raw_title = scene.get("display_title", scene.get("word", tag.upper()))
        display_title = cls.clean_display_title(raw_title, scene.get("word", ""))

        counting_num = cls.detect_counting_target(scene, category, badge_text)
        num_words = {"ONE": 1, "TWO": 2, "THREE": 3, "FOUR": 4, "FIVE": 5, "SIX": 6, "SEVEN": 7, "EIGHT": 8, "NINE": 9, "TEN": 10}
        title_upper = display_title.upper()
        already_has_num = (str(counting_num) in title_upper) or any(nw in title_upper.split() for nw, nv in num_words.items() if nv == counting_num)
        if counting_num > 1 and not already_has_num:
            display_title = f"{display_title} ({counting_num})"

        # Layout và Font chữ thích ứng thông minh (Safe Margin Guard: max 920px)
        max_title_w = width - 160  # 920px an toàn tuyệt đối trên màn 1080p
        base_title_size = 68
        title_font = cls._get_font(["segoeuib.ttf", "arialbd.ttf"], base_title_size)

        dummy_img = Image.new("RGBA", (1, 1))
        dummy_draw = ImageDraw.Draw(dummy_img)
        bbox = dummy_draw.textbbox((0, 0), display_title, font=title_font)
        title_w = bbox[2] - bbox[0]

        title_lines = [display_title]
        if title_w > max_title_w:
            scaled_size = max(38, int(base_title_size * (max_title_w / title_w)))
            title_font = cls._get_font(["segoeuib.ttf", "arialbd.ttf"], scaled_size)
            bbox = dummy_draw.textbbox((0, 0), display_title, font=title_font)
            title_w = bbox[2] - bbox[0]

            if title_w > max_title_w and " " in display_title:
                w_parts = display_title.split()
                mid = max(1, len(w_parts) // 2)
                title_lines = [" ".join(w_parts[:mid]), " ".join(w_parts[mid:])]
                title_font = cls._get_font(["segoeuib.ttf", "arialbd.ttf"], 50)

        badge_str = str(badge_text).strip() if badge_text else f"⭐ {tag.upper()} ⭐"
        badge_str = badge_str.replace("★", "⭐")

        # Chuẩn bị danh sách chunk thông minh cho phụ đề (Dynamic Subtitle Chunking)
        # Giúp phụ đề luôn vừa vặn trong vùng an toàn, không bị dồn 3 từ quá dài tràn mép
        sub_chunks = []
        cur_c = []
        cur_len = 0
        for w_dict in words_data:
            w_str = w_dict["word"]
            if cur_c and (len(cur_c) >= 3 or (len(cur_c) >= 2 and (cur_len + len(w_str) > 13))):
                sub_chunks.append(cur_c)
                cur_c = [w_dict]
                cur_len = len(w_str)
            else:
                cur_c.append(w_dict)
                cur_len += len(w_str)
        if cur_c:
            sub_chunks.append(cur_c)

        # Tính toán thanh tiến trình Retention Bar liên hoàn theo số tập
        total_ep_scenes = max(1, total_scenes)

        # Các hạt bụi ánh sáng cố định cho scene này
        random.seed(42 + scene_idx * 17)
        particles = [
            {
                "orig_x": (i * 137) % width,
                "orig_y": (i * 243) % height,
                "speed": random.uniform(32, 45),
                "radius": 4 + (i % 5),
                "phase": random.uniform(0, 10)
            }
            for i in range(25)
        ]

        card_center_x = width // 2
        base_card_y = 780
        sub_box_y = 1500

        def make_frame(t: float) -> np.ndarray:
            frame = bg_blurred.copy()
            draw = ImageDraw.Draw(frame, "RGBA")

            # 1. Hạt bụi vàng / bokeh trôi lơ lửng
            for p in particles:
                cur_y = int((p["orig_y"] - t * p["speed"]) % height)
                cur_x = int(p["orig_x"] + 20 * math.sin(t * 1.6 + p["phase"]))
                alpha = int(95 + 65 * math.sin(t * 2.0 + p["phase"]))
                pr = p["radius"]
                draw.ellipse([cur_x - pr, cur_y - pr, cur_x + pr, cur_y + pr], fill=(255, 255, 255, alpha))

            # 2. Thanh Retention Progress Bar ở đỉnh màn hình (TikTok Style liên hoàn)
            t_ratio_in_scene = min(1.0, max(0.0, t / duration))
            progress_ratio = min(1.0, max(0.0, ((scene_idx - 1) + t_ratio_in_scene) / total_ep_scenes))
            bar_w = int(width * progress_ratio)

            draw.rectangle([0, 0, width, 14], fill=(0, 0, 0, 100))
            if bar_w > 0:
                for bx in range(bar_w):
                    r = int(255)
                    g = int(220 - (bx / width) * 75)
                    b = int(20 + (bx / width) * 95)
                    draw.line([(bx, 0), (bx, 14)], fill=(r, g, b, 255))
                draw.ellipse([bar_w - 9, 0, bar_w + 9, 14], fill=(255, 255, 255, 240))

            # 3. Top Badge (Sleek Dark Frosted Glassmorphism với Full Color Icons / Emojis)
            bbox = draw.textbbox((0, 0), badge_str, font=badge_font)
            bw = bbox[2] - bbox[0]
            bh = bbox[3] - bbox[1]
            px0 = (width - bw) // 2 - 38
            
            # Top Badge spring slide-down (Remotion Spring)
            b_spring = Spring.calculate(t - 0.05, mass=1.0, stiffness=120.0, damping=13.0)
            py_drop = int(35 * (1.0 - min(1.0, max(0.0, b_spring))))
            py0 = 150 - py_drop
            px1 = px0 + bw + 76
            py1 = py0 + bh + 34

            draw.rounded_rectangle([px0, py0 + 6, px1, py1 + 8], radius=32, fill=(0, 0, 0, 80))
            draw.rounded_rectangle([px0, py0, px1, py1], radius=30, fill=(15, 23, 42, 200), outline=(255, 255, 255, 150), width=3)
            # Vẽ văn bản có icon màu sắc rực rỡ
            try:
                draw.text(((px0 + px1) // 2, (py0 + py1) // 2 - 2), badge_str, font=badge_font, fill="#FFFFFF", anchor="mm", embedded_color=True)
            except Exception:
                draw.text(((px0 + px1) // 2, (py0 + py1) // 2 - 2), badge_str, font=badge_font, fill="#FFFFFF", anchor="mm")

            # 4. Hero 3D Card (Remotion Spring Elastic Pop-in & Subtle Float)
            s_val = Spring.calculate(t - 0.1, mass=1.0, stiffness=125.0, damping=12.0)
            float_y = 12.0 * math.sin(t * 2.6) if t >= 0.7 else 0.0
            card_scale = min(1.08, max(0.01, s_val + (0.02 * math.sin(t * 2.6) if t >= 0.7 else 0.0)))
            cur_card_y = base_card_y + float_y

            card_size = int(680 * card_scale)
            if card_size > 20:
                cx0 = card_center_x - card_size // 2
                cy0 = int(cur_card_y - card_size // 2)
                cx1 = cx0 + card_size
                cy1 = cy0 + card_size

                # Bóng đổ mềm đa tầng
                draw.rounded_rectangle([cx0 - 15, cy0 + 15, cx1 + 15, cy1 + 45], radius=52, fill=(0, 0, 0, 95))
                # Thẻ kính Frosted White
                draw.rounded_rectangle([cx0, cy0, cx1, cy1], radius=48, fill=(255, 255, 255, 240), outline=(255, 255, 255, 255), width=6)

                if counting_num > 1:
                    # Chế độ ĐẾM SỐ (Counting Mode): hiển thị đúng N vật thể kèm huy hiệu số 1..N
                    grid_pos = cls.get_counting_grid_positions(counting_num, card_size, card_size)
                    num_badge_font = cls._get_font(["segoeuib.ttf", "arialbd.ttf"], max(18, int(card_size * 0.038)))
                    for k_idx, (gx, gy, gsz) in enumerate(grid_pos, 1):
                        k_t = t - 0.12 - (k_idx - 1) * 0.07
                        k_spring = Spring.calculate(k_t, mass=1.0, stiffness=140.0, damping=13.0)
                        k_scale = max(0.0, min(1.08, k_spring))
                        if k_scale > 0.04:
                            sub_sz = int(gsz * k_scale)
                            k_float = 4.0 * math.sin(t * 3.2 + k_idx * 1.1) if t >= 0.7 else 0.0
                            ix = cx0 + gx - sub_sz // 2
                            iy = int(cy0 + gy + k_float - sub_sz // 2)
                            sub_hero = hero_img.resize((sub_sz, sub_sz), Image.Resampling.LANCZOS)
                            sub_mask = Image.new("L", (sub_sz, sub_sz), 0)
                            sub_mask_draw = ImageDraw.Draw(sub_mask)
                            sub_mask_draw.rounded_rectangle([0, 0, sub_sz, sub_sz], radius=int(sub_sz * 0.22), fill=255)
                            frame.paste(sub_hero, (ix, iy), sub_mask)

                            # Huy hiệu đếm số 1, 2, ..., N
                            badge_r = max(12, int(sub_sz * 0.11))
                            bx = ix + sub_sz - badge_r + 2
                            by = iy + badge_r - 2
                            draw.ellipse([bx - badge_r, by - badge_r, bx + badge_r, by + badge_r], fill=(234, 88, 12, 255), outline=(255, 255, 255, 255), width=2)
                            draw.text((bx, by - 1), str(k_idx), font=num_badge_font, fill="#FFFFFF", anchor="mm")
                else:
                    img_size = int(card_size * 0.90)
                    hero_resized = hero_img.resize((img_size, img_size), Image.Resampling.LANCZOS)
                    mask = Image.new("L", (img_size, img_size), 0)
                    mask_draw = ImageDraw.Draw(mask)
                    mask_draw.rounded_rectangle([0, 0, img_size, img_size], radius=38, fill=255)

                    ix = card_center_x - img_size // 2
                    iy = int(cur_card_y - img_size // 2)
                    frame.paste(hero_resized, (ix, iy), mask)

            # 5. Tiêu đề Phonics Spelled Heading (Remotion Spring Entrance & Anti-Overflow Guard)
            h_spring = Spring.calculate(t - 0.25, mass=1.0, stiffness=135.0, damping=13.0)
            if h_spring > 0:
                h_y = int(1260 - 25 * (1.0 - min(1.0, h_spring)))
                if len(title_lines) == 1:
                    draw.text((width // 2, h_y), title_lines[0], font=title_font, fill="#FFFFFF", stroke_width=8, stroke_fill="#0F172A", anchor="mm")
                else:
                    line_gap = 56
                    start_y = h_y - (len(title_lines) - 1) * line_gap // 2
                    for l_idx, line_txt in enumerate(title_lines):
                        cur_ly = start_y + l_idx * line_gap
                        draw.text((width // 2, cur_ly), line_txt, font=title_font, fill="#FFFFFF", stroke_width=7, stroke_fill="#0F172A", anchor="mm")

            # 6. Phụ đề nảy chữ Kinetic Typography (Alex Hormozi / TikTok Style với Anti-Overflow Guard)
            if words_data and sub_chunks:
                first_w_start = float(words_data[0]["start"])
                last_w_end = float(words_data[-1]["end"])
                # Chỉ hiển thị phụ đề khi giọng đọc thực sự phát âm (tránh hiện trước quá sớm hoặc đọng lại ở outro)
                if (first_w_start - 0.20) <= t <= (last_w_end + 0.45):
                    # Tìm từ active
                    active_idx = 0
                    for wi, wd in enumerate(words_data):
                        if wd["start"] <= t <= wd["end"]:
                            active_idx = wi
                            break
                        elif t > wd["end"]:
                            active_idx = wi

                    # Tìm chunk chứa từ active
                    chunk_words = sub_chunks[0]
                    for c_cand in sub_chunks:
                        g_indices = [x["global_idx"] for x in c_cand]
                        if active_idx in g_indices:
                            chunk_words = c_cand
                            break
                        elif g_indices and g_indices[-1] < active_idx:
                            chunk_words = c_cand

                    # Đo kích thước ban đầu với font chuẩn
                    MAX_SUB_W = 860  # Vùng an toàn: cách mép tối thiểu 110px mỗi bên
                    base_act_sz = 68
                    base_norm_sz = 54
                    sub_gap = 22
                    sc_pad_x = 34

                    f_act = cls._get_font(["segoeuib.ttf", "arialbd.ttf"], base_act_sz)
                    f_norm = cls._get_font(["segoeuib.ttf", "arialbd.ttf"], base_norm_sz)

                    raw_words_w = 0
                    word_measurements = []
                    for w_info in chunk_words:
                        is_active = (w_info["global_idx"] == active_idx)
                        f_to_use = f_act if is_active else f_norm
                        bb = draw.textbbox((0, 0), w_info["word"].upper(), font=f_to_use)
                        w = bb[2] - bb[0]
                        word_measurements.append((w_info, w, is_active))
                        raw_words_w += w
                    raw_words_w += sub_gap * max(0, len(chunk_words) - 1)
                    total_box_w = raw_words_w + sc_pad_x * 2

                    # Co kích thước font nếu box vượt quá giới hạn an toàn 860px
                    if total_box_w > MAX_SUB_W:
                        scale = (MAX_SUB_W - sc_pad_x * 2) / max(1, raw_words_w)
                        scaled_act = max(36, int(base_act_sz * scale))
                        scaled_norm = max(28, int(base_norm_sz * scale))
                        sub_gap = max(12, int(sub_gap * scale))

                        f_act = cls._get_font(["segoeuib.ttf", "arialbd.ttf"], scaled_act)
                        f_norm = cls._get_font(["segoeuib.ttf", "arialbd.ttf"], scaled_norm)

                        raw_words_w = 0
                        word_measurements = []
                        for w_info in chunk_words:
                            is_active = (w_info["global_idx"] == active_idx)
                            f_to_use = f_act if is_active else f_norm
                            bb = draw.textbbox((0, 0), w_info["word"].upper(), font=f_to_use)
                            w = bb[2] - bb[0]
                            word_measurements.append((w_info, w, is_active))
                            raw_words_w += w
                        raw_words_w += sub_gap * max(0, len(chunk_words) - 1)
                        total_box_w = raw_words_w + sc_pad_x * 2

                    # Canh giữa và kẹp an toàn (Clamp Guard)
                    box_x0 = max(40, min(width - 40 - total_box_w, (width - total_box_w) // 2))
                    box_x1 = box_x0 + total_box_w
                    sc_y0 = sub_box_y - 64
                    sc_y1 = sub_box_y + 64

                    # Vẽ nền pill bo góc sang trọng
                    draw.rounded_rectangle([box_x0, sc_y0 + 5, box_x1, sc_y1 + 7], radius=32, fill=(0, 0, 0, 90))
                    draw.rounded_rectangle([box_x0, sc_y0, box_x1, sc_y1], radius=30, fill=(15, 23, 42, 210), outline=(255, 255, 255, 120), width=3)

                    cur_w_x = box_x0 + sc_pad_x
                    for w_info, w, is_active in word_measurements:
                        f_to_use = f_act if is_active else f_norm
                        wx = cur_w_x + w // 2
                        wy = sub_box_y
                        text_str = w_info["word"].upper()

                        if is_active:
                            draw.text((wx, wy - 3), text_str, font=f_to_use, fill="#FFE600", stroke_width=8, stroke_fill="#000000", anchor="mm")
                        else:
                            draw.text((wx, wy), text_str, font=f_to_use, fill="#FFFFFF", stroke_width=6, stroke_fill="#1F2937", anchor="mm")

                        cur_w_x += w + sub_gap

            return np.array(frame.convert("RGB"))

        return VideoClip(make_frame, duration=duration)
