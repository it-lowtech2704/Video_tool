# -*- coding: utf-8 -*-
"""
GEMINI & IMAGEN 3 GENERATOR FOR KIDS SERIES
===========================================
Tự động sinh hình ảnh nhân vật & đồ vật chuẩn hoạt hình 3D Pixar Disney 
thông qua Google Imagen 3 API (Google AI Studio).
Tuyệt đối không lấy ảnh ngẫu nhiên từ Unsplash hoặc Giphy.
"""

import os
import json
import base64
import urllib.request
from pathlib import Path
from typing import Optional

class KidsImageAIEngine:
    """Bộ tạo ảnh AI chuẩn 3D Pixar dành riêng cho nội dung thiếu nhi."""

    MODEL_NAME = "imagen-3.0-generate-002"
    API_URL_TEMPLATE = "https://generativelanguage.googleapis.com/v1beta/models/{model}:predict?key={key}"

    PROMPT_STYLE_PREFIX = (
        "Cute adorable 3D Pixar Disney animation style, cheerful smiling expression, "
        "friendly and charming character, clean solid pastel background, soft studio lighting, "
        "vibrant warm colors, high quality render for toddlers educational book: "
    )

    @classmethod
    def get_api_key(cls, tracker_data: Optional[dict] = None) -> Optional[str]:
        """Lấy Gemini API Key từ tracker, file cấu hình hoặc biến môi trường."""
        if tracker_data and tracker_data.get("gemini_api_key"):
            return tracker_data.get("gemini_api_key").strip()
        env_key = os.environ.get("GEMINI_API_KEY")
        if env_key:
            return env_key.strip()
        # Thử đọc từ file .env nếu có
        env_file = Path(__file__).resolve().parent.parent / ".env"
        if env_file.is_file():
            try:
                for line in env_file.read_text(encoding="utf-8").splitlines():
                    if line.startswith("GEMINI_API_KEY="):
                        return line.split("=", 1)[1].strip().strip('"').strip("'")
            except Exception:
                pass
        return None

    @staticmethod
    def _is_online(timeout: float = 0.8) -> bool:
        """Kiểm tra nhanh kết nối Internet bằng raw IP tránh nghẽn DNS."""
        import socket
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(timeout)
            s.connect(("1.1.1.1", 53))
            s.close()
            return True
        except Exception:
            return False

    @classmethod
    def generate_image(
        cls,
        subject: str,
        output_path: Path,
        api_key: Optional[str] = None,
        custom_prompt: Optional[str] = None,
        aspect_ratio: str = "1:1"
    ) -> bool:
        """Sinh hình ảnh 3D chất lượng cao từ Gemini Imagen 3 và lưu vào output_path."""
        if not cls._is_online():
            return False

        key = api_key or cls.get_api_key()
        if not key:
            print("  [!] Chưa tìm thấy GEMINI_API_KEY để tự động tạo ảnh bằng AI.")
            return False

        prompt = custom_prompt or f"{cls.PROMPT_STYLE_PREFIX}{subject}"
        url = cls.API_URL_TEMPLATE.format(model=cls.MODEL_NAME, key=key)

        valid_aspect_ratios = {"1:1", "9:16", "16:9", "3:4", "4:3"}
        ratio = aspect_ratio if aspect_ratio in valid_aspect_ratios else "1:1"

        payload = {
            "instances": [
                {"prompt": prompt}
            ],
            "parameters": {
                "sampleCount": 1,
                "aspectRatio": ratio,
                "personGeneration": "ALLOW_ADULT"
            }
        }

        try:
            req_data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=req_data,
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            print(f"  [AI] Đang kết nối Gemini Imagen 3 để vẽ: '{subject}' (Chuẩn 3D Pixar)...")
            with urllib.request.urlopen(req, timeout=30) as resp:
                result = json.loads(resp.read().decode("utf-8"))

            predictions = result.get("predictions", [])
            if not predictions:
                print(f"  [!] Imagen 3 không trả về ảnh cho '{subject}'.")
                return False

            b64_img = predictions[0].get("bytesBase64Encoded")
            if not b64_img:
                return False

            img_bytes = base64.b64decode(b64_img)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, "wb") as f:
                f.write(img_bytes)

            print(f"  [✓] ĐÃ TẠO ẢNH 3D PIXAR THÀNH CÔNG: {output_path.name} ({len(img_bytes)} bytes)")
            return True

        except Exception as e:
            print(f"  [!] Lỗi khi gọi Gemini Imagen 3: {e}")
            return False
