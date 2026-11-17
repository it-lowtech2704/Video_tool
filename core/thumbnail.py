# -*- coding: utf-8 -*-
"""
THUMBNAIL & POSTER ENGINE: Viral 9:16 Shorts Cover Art Generator
================================================================
Tự động thiết kế ảnh bìa chuẩn YouTube Shorts / TikTok (1080x1920)
với font chữ nổi bật 3D, nhân vật hoạt hình trung tâm và màu sắc rực rỡ.
Đồng thời tạo clip ngắn 0.5s để chèn làm Poster Frame đầu video.
"""

from pathlib import Path
from typing import List, Tuple, Optional
from PIL import Image, ImageDraw, ImageFont
import numpy as np

try:
    from moviepy import ImageClip
except ImportError:
    from moviepy.editor import ImageClip


class KidsThumbnailGenerator:
    """Tạo ảnh bìa và frame mở đầu siêu hút mắt cho video thiếu nhi."""

    @staticmethod
    def _hex_to_rgb(hex_str: str) -> Tuple[int, int, int]:
        h = hex_str.lstrip("#")
        return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

    @classmethod
    def create_thumbnail(
        cls,
        episode_title: str,
        badge_text: str,
        words: List[str],
        bg_colors: List[str],
        main_image_path: Optional[Path],
        output_path: Path
    ) -> Path:
        """Tạo ảnh bìa 1080x1920 chuẩn 9:16."""
        width, height = 1080, 1920

        c_top = cls._hex_to_rgb(bg_colors[0]) if len(bg_colors) > 0 else (254, 243, 199)
        c_bot = cls._hex_to_rgb(bg_colors[1]) if len(bg_colors) > 1 else (254, 226, 226)

        # 1. Vẽ nền gradient dọc
        base = Image.new("RGBA", (width, height), (255, 255, 255, 255))
        draw = ImageDraw.Draw(base)

        for y in range(height):
            ratio = y / float(height)
            r = int(c_top[0] * (1 - ratio) + c_bot[0] * ratio)
            g = int(c_top[1] * (1 - ratio) + c_bot[1] * ratio)
            b = int(c_top[2] * (1 - ratio) + c_bot[2] * ratio)
            draw.line([(0, y), (width, y)], fill=(r, g, b, 255))

        # 2. Họa tiết trang trí (bong bóng/ngôi sao pastel)
        overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw_ov = ImageDraw.Draw(overlay)

        sparkle_coords = [
            (120, 250, 70), (960, 280, 60), (100, 850, 90),
            (980, 920, 80), (140, 1500, 75), (940, 1450, 65)
        ]
        for sx, sy, sr in sparkle_coords:
            draw_ov.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 255, 255, 90))

        import re
        badge_clean = re.sub(r'[^\w\s-]', '', badge_text).strip()
        if not badge_clean:
            badge_clean = "ENGLISH FOR KIDS"

        badge_w, badge_h = 750, 95
        bx = (width - badge_w) // 2
        by = 180
        draw_ov.rounded_rectangle(
            [bx, by, bx + badge_w, by + badge_h],
            radius=45,
            fill=(255, 255, 255, 230),
            outline=(245, 158, 11, 255),
            width=5
        )

        def _load_font(font_name: str, size: int):
            for p in [Path("C:/Windows/Fonts") / font_name, Path("C:/Windows/Fonts/arialbd.ttf"), Path("C:/Windows/Fonts/segoeuib.ttf")]:
                if p.is_file():
                    try:
                        return ImageFont.truetype(str(p), size)
                    except Exception:
                        pass
            try:
                return ImageFont.truetype(font_name, size)
            except Exception:
                return ImageFont.load_default()

        font_badge = _load_font("arialbd.ttf", 38)
        font_title = _load_font("arialbd.ttf", 72)
        font_sub = _load_font("arialbd.ttf", 36)
        font_words = _load_font("arialbd.ttf", 46)

        # Vẽ chữ Badge
        draw_ov.text((width // 2, by + badge_h // 2), badge_clean, font=font_badge, fill=(217, 119, 6), anchor="mm")

        # 4. Tiêu đề lớn trung tâm (Title Card)
        t_y = 350
        title_text = episode_title.upper()

        # Hiệu ứng chữ viền & bóng đổ (Drop Shadow)
        for ox, oy in [(-4, -4), (4, -4), (-4, 4), (4, 4), (0, 6)]:
            draw_ov.text((width // 2 + ox, t_y + oy), title_text, font=font_title, fill=(30, 41, 59), anchor="mm")
        draw_ov.text((width // 2, t_y), title_text, font=font_title, fill=(255, 255, 255), anchor="mm")

        sub_text = "FUN ENGLISH FOR KIDS & TODDLERS"
        draw_ov.text((width // 2, t_y + 80), sub_text, font=font_sub, fill=(71, 85, 105), anchor="mm")

        base = Image.alpha_composite(base, overlay)

        # 5. Đặt nhân vật hoạt hình chính ở trung tâm (Main Sticker - Phóng to nổi bật)
        if main_image_path and main_image_path.exists():
            try:
                char_img = Image.open(main_image_path)
                if hasattr(char_img, "is_animated") and char_img.is_animated:
                    char_img.seek(0)
                char_img = char_img.convert("RGBA")

                # Phóng to nổi bật 620px
                target_size = 620
                scale = target_size / max(char_img.width, char_img.height)
                new_w = max(10, int(char_img.width * scale))
                new_h = max(10, int(char_img.height * scale))
                char_img = char_img.resize((new_w, new_h), Image.Resampling.LANCZOS)
                cx = (width - new_w) // 2
                cy = 480 + (target_size - new_h) // 2

                # Vẽ vầng hào quang sau lưng nhân vật
                halo = Image.new("RGBA", (width, height), (0, 0, 0, 0))
                draw_halo = ImageDraw.Draw(halo)
                hr = 400
                draw_halo.ellipse(
                    [(width // 2) - hr, (cy + new_h // 2) - hr,
                     (width // 2) + hr, (cy + new_h // 2) + hr],
                    fill=(255, 255, 255, 210)
                )
                base = Image.alpha_composite(base, halo)

                # Dán nhân vật
                base.paste(char_img, (cx, cy), char_img)
            except Exception as e:
                print(f"  [!] Lỗi dán nhân vật thumbnail: {e}")

        # 6. Hộp danh sách từ vựng (Word Chips)
        chips_ov = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw_chips = ImageDraw.Draw(chips_ov)

        w_box_w, w_box_h = 920, 130
        w_box_x = (width - w_box_w) // 2
        w_box_y = 1250
        draw_chips.rounded_rectangle(
            [w_box_x, w_box_y, w_box_x + w_box_w, w_box_y + w_box_h],
            radius=65,
            fill=(255, 255, 255, 240),
            outline=(59, 130, 246, 255),
            width=6
        )

        words_display = "   •   ".join([w.upper() for w in words[:4]])
        draw_chips.text(
            (width // 2, w_box_y + w_box_h // 2),
            words_display,
            font=font_words,
            fill=(30, 64, 175),
            anchor="mm"
        )

        # 7. Nút Call to Action dưới cùng
        btn_w, btn_h = 600, 100
        btn_x = (width - btn_w) // 2
        btn_y = 1480
        draw_chips.rounded_rectangle(
            [btn_x, btn_y, btn_x + btn_w, btn_y + btn_h],
            radius=50,
            fill=(239, 68, 68, 255),
            outline=(255, 255, 255, 255),
            width=5
        )
        draw_chips.text(
            (width // 2, btn_y + btn_h // 2),
            "LEARN WITH ME!",
            font=font_badge,
            fill=(255, 255, 255),
            anchor="mm"
        )

        # 8. Logo kênh ở góc dưới bên phải (Bottom-Right Logo, không viền)
        logo_path = Path("logo.png")
        if not logo_path.exists():
            logo_path = Path(__file__).resolve().parent.parent / "logo.png"

        if logo_path.exists():
            try:
                logo_raw = Image.open(logo_path).convert("RGBA")
                thumb_logo_size = 170
                logo_raw = logo_raw.resize((thumb_logo_size, thumb_logo_size), Image.Resampling.LANCZOS)
                tlx = width - thumb_logo_size - 45
                tly = height - thumb_logo_size - 45
                chips_ov.paste(logo_raw, (tlx, tly), logo_raw)
            except Exception as e:
                pass

        final_img = Image.alpha_composite(base, chips_ov).convert("RGB")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        final_img.save(output_path, "JPEG", quality=95)
        try:
            print(f"  [+] Da tao anh bia Thumbnail 9:16: {output_path.name}")
        except Exception:
            pass
        return output_path

    @classmethod
    def create_poster_clip(cls, thumbnail_path: Path, duration: float = 0.5) -> ImageClip:
        """Tạo clip tĩnh 0.5 giây của ảnh bìa để làm Poster Frame mở đầu video."""
        clip = ImageClip(str(thumbnail_path))
        if hasattr(clip, "with_duration"):
            clip = clip.with_duration(duration)
        else:
            clip = clip.set_duration(duration)
        return clip
