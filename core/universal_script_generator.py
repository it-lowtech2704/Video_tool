# -*- coding: utf-8 -*-
"""
UNIVERSAL SCRIPT & SCENE PLANNER
================================
Tự động chuyển đổi bất kỳ văn bản, bài báo, chủ đề hoặc ý tưởng
thành kịch bản phân cảnh video chuẩn (gồm lời thoại & prompt vẽ ảnh AI)
sử dụng Google Gemini API.
"""

import os
import json
import re
import urllib.request
from pathlib import Path
from typing import Dict, Any, List, Optional


class UniversalScriptPlanner:
    """Bộ lập kịch bản phân cảnh đa năng cho cả video dọc 9:16 và ngang 16:9."""

    MODELS = ["gemini-2.5-flash", "gemini-1.5-flash"]
    API_URL_TEMPLATE = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"

    STYLE_PROMPT_MAP = {
        "pixar": "Cute 3D Pixar Disney animated style, soft lighting, vibrant warm colors, expressive character, high quality 3D render",
        "cinematic": "Cinematic photorealistic 8k, dramatic cinematic lighting, hyper-realistic details, masterpiece, shot on 35mm lens",
        "anime": "Beautiful anime studio art style, Makoto Shinkai aesthetic, vibrant sky, gorgeous scenery, clean lines",
        "educational": "Clean friendly educational illustration, bright cheerful pastel background, high contrast, minimalist 3D icons",
        "cyberpunk": "Cyberpunk neon sci-fi style, glowing holographic lights, dark rainy city ambiance, futuristic ultra details"
    }

    VOICE_SUGGESTIONS = {
        "vi": {
            "female": "vi-VN-HoaiMyNeural",
            "male": "vi-VN-NamMinhNeural"
        },
        "en": {
            "female": "en-US-AnaNeural",
            "male": "en-US-ChristopherNeural"
        }
    }

    @classmethod
    def get_api_key(cls) -> Optional[str]:
        """Đọc GEMINI_API_KEY từ biến môi trường hoặc file .env."""
        env_key = os.environ.get("GEMINI_API_KEY")
        if env_key:
            return env_key.strip()
        env_file = Path(__file__).resolve().parent.parent / ".env"
        if env_file.is_file():
            try:
                for line in env_file.read_text(encoding="utf-8").splitlines():
                    if line.startswith("GEMINI_API_KEY="):
                        return line.split("=", 1)[1].strip().strip('"').strip("'")
            except Exception:
                pass
        return None

    @classmethod
    def plan_script(
        cls,
        raw_text: str,
        aspect_ratio: str = "9:16",
        style_key: str = "pixar",
        language: str = "vi",
        voice_gender: str = "female",
        api_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Tạo kịch bản phân cảnh từ văn bản đầu vào thông qua Gemini."""
        key = api_key or cls.get_api_key()
        style_prefix = cls.STYLE_PROMPT_MAP.get(style_key, cls.STYLE_PROMPT_MAP["pixar"])
        voice_id = cls.VOICE_SUGGESTIONS.get(language, cls.VOICE_SUGGESTIONS["vi"]).get(voice_gender, "vi-VN-HoaiMyNeural")

        is_shorts = (aspect_ratio == "9:16")
        scene_count = "3 đến 4 phân cảnh (mỗi cảnh khoảng 5-8 giây, tổng video 25-35 giây)" if is_shorts else "4 đến 6 phân cảnh (tổng video 45-90 giây)"

        system_instruction = f"""
Bạn là chuyên gia biên kịch và đạo diễn video ngắn triệu view (Shorts, TikTok, YouTube).
Nhiệm vụ của bạn là nhận nội dung hoặc ý tưởng từ người dùng và chuyển thể thành kịch bản phân cảnh video hoàn hảo.

Yêu cầu kỹ thuật:
- Tỉ lệ video: {aspect_ratio} ({'Video Dọc Shorts' if is_shorts else 'Video Ngang YouTube'})
- Phong cách hình ảnh: {style_prefix}
- Ngôn ngữ lời bình (voiceover): {'Tiếng Việt hấp dẫn, truyền cảm, cuốn hút' if language == 'vi' else 'Natural English with great hook'}
- Số lượng phân cảnh: {scene_count}
- Mỗi phân cảnh PHẢI CÓ:
  1. `display_title`: Tiêu đề ngắn gọn 2-4 từ hiển thị làm phụ đề nổi bật trên màn hình.
  2. `voiceover`: Câu thoại lời bình tự nhiên, không chứa ký tự lạ, dễ đọc cho AI TTS.
  3. `image_prompt`: Câu prompt tiếng Anh mô tả chi tiết cảnh vẽ cho AI (Imagen 3). Bắt đầu bằng phong cách '{style_prefix}: ...', mô tả bối cảnh, chủ thể, ánh sáng, góc máy. TUYỆT ĐỐI KHÔNG chứa chữ/text bên trong ảnh.
  4. `estimated_duration`: Thời lượng ước tính (giây), khoảng 5 đến 8 giây.

Trả về DUY NHẤT một khối JSON hợp lệ theo cấu trúc mẫu sau (không kèm lời giải thích nào khác):
{{
  "title": "Tiêu đề video hấp dẫn",
  "topic": "Chủ đề chính",
  "aspect_ratio": "{aspect_ratio}",
  "style": "{style_key}",
  "language": "{language}",
  "voice_id": "{voice_id}",
  "scenes": [
    {{
      "scene_index": 1,
      "display_title": "Khởi Đầu Bí Ẩn",
      "voiceover": "Bạn có biết rằng đại dương sâu thẳm ẩn chứa những điều kỳ diệu chưa từng thấy?",
      "image_prompt": "{style_prefix}: A mysterious glowing underwater scene with friendly sea creatures, soft blue ambient light, vertical composition",
      "estimated_duration": 6.0
    }}
  ]
}}
"""

        user_prompt = f"Nội dung / Ý tưởng người dùng cung cấp:\n\"\"\"\n{raw_text.strip()}\n\"\"\""

        if not key:
            print("  [!] Không có API Key, sử dụng kịch bản dự phòng...")
            return cls._generate_fallback_script(raw_text, aspect_ratio, style_prefix, voice_id, language)

        for model in cls.MODELS:
            try:
                url = cls.API_URL_TEMPLATE.format(model=model, key=key)
                payload = {
                    "contents": [
                        {
                            "parts": [
                                {"text": f"{system_instruction}\n\n{user_prompt}"}
                            ]
                        }
                    ],
                    "generationConfig": {
                        "temperature": 0.7,
                        "responseMimeType": "application/json"
                    }
                }

                req = urllib.request.Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST"
                )

                with urllib.request.urlopen(req, timeout=40) as response:
                    res_body = json.loads(response.read().decode("utf-8"))

                candidates = res_body.get("candidates", [])
                if candidates:
                    text_out = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                    clean_json = cls._extract_clean_json(text_out)
                    if clean_json:
                        parsed = json.loads(clean_json)
                        parsed["aspect_ratio"] = aspect_ratio
                        parsed["voice_id"] = voice_id
                        return parsed

            except Exception as e:
                print(f"  [!] Lỗi khi gọi Gemini model {model}: {e}")
                continue

        # Nếu thất bại toàn bộ model (ví dụ mạng hoặc quota), dùng fallback
        return cls._generate_fallback_script(raw_text, aspect_ratio, style_prefix, voice_id, language)

    @classmethod
    def _extract_clean_json(cls, text: str) -> Optional[str]:
        """Lọc lấy chuỗi JSON thuần từ output của mô hình."""
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()

        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            return match.group(0)
        return text if text.startswith("{") and text.endswith("}") else None

    @classmethod
    def _generate_fallback_script(
        cls,
        raw_text: str,
        aspect_ratio: str,
        style_prefix: str,
        voice_id: str,
        language: str
    ) -> Dict[str, Any]:
        """Tạo kịch bản dự phòng khi offline hoặc API lỗi."""
        clean_text = raw_text.strip()[:100] or "Chủ đề tự động"
        return {
            "title": f"Video: {clean_text[:30]}",
            "topic": clean_text[:40],
            "aspect_ratio": aspect_ratio,
            "style": "pixar",
            "language": language,
            "voice_id": voice_id,
            "scenes": [
                {
                    "scene_index": 1,
                    "display_title": "Khám Phá Mới",
                    "voiceover": f"Chào mừng bạn đến với video hôm nay. Chúng ta cùng tìm hiểu về: {clean_text}.",
                    "image_prompt": f"{style_prefix}: A charming bright scene illustrating {clean_text}, cute 3D character smiling, highly detailed",
                    "estimated_duration": 6.0
                },
                {
                    "scene_index": 2,
                    "display_title": "Điều Thú Vị",
                    "voiceover": "Đây là một trong những điều đặc biệt nhất mà có thể bạn chưa từng nghe qua.",
                    "image_prompt": f"{style_prefix}: An astonishing creative scene with magic sparkles, cinematic lighting, cute details",
                    "estimated_duration": 6.0
                },
                {
                    "scene_index": 3,
                    "display_title": "Cảm Ơn Bạn",
                    "voiceover": "Hãy nhấn like và đăng ký kênh để xem thêm nhiều video thú vị mỗi ngày nhé!",
                    "image_prompt": f"{style_prefix}: Cheerful cute character waving goodbye, happy smile, celebration confetti background",
                    "estimated_duration": 5.0
                }
            ]
        }
