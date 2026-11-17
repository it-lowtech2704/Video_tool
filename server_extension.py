# -*- coding: utf-8 -*-
"""
LOCAL AUTOMATION SERVER FOR CHROME EXTENSION
============================================
FastAPI Bridge server kết nối trực tiếp Chrome Extension Side Panel
với pipeline sản xuất video của máy tính:
1. Tiếp nhận nội dung thô / bài báo từ Extension.
2. Gọi Gemini lập kịch bản phân cảnh chuẩn (Text + Image Prompt).
3. Gọi Imagen 3 vẽ ảnh AI 100% theo từng phân cảnh.
4. Gọi Edge-TTS tạo giọng đọc tự nhiên.
5. Ghép nối thành phẩm video MP4 hoàn chỉnh bằng FFmpeg/MoviePy.
"""

import os
import sys
import time
import base64
import uuid
import threading
import subprocess
from pathlib import Path
from typing import Dict, Any, List, Optional

from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

# Thêm thư mục gốc vào sys.path để nạp core
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from core.universal_script_generator import UniversalScriptPlanner
from core.universal_composer import UniversalVideoComposer
from core.image_generator import KidsImageAIEngine

app = FastAPI(
    title="Chrome Video Automation Bridge Server",
    description="Local backend for Chrome Extension Video Automation",
    version="1.0.0"
)

# Kích hoạt CORS cho Extension trên trình duyệt
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Bộ lưu trữ tiến trình các tác vụ đang chạy
TASKS: Dict[str, Dict[str, Any]] = {}

# Đường dẫn lưu trữ
OUTPUT_DIR = ROOT_DIR / "output" / "extension_creations"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TEMP_IMG_DIR = ROOT_DIR / "temp_build" / "ext_images"
TEMP_IMG_DIR.mkdir(parents=True, exist_ok=True)


# ==============================================================================
# PYDANTIC SCHEMAS (DATA CONTRACTS)
# ==============================================================================

class PlanScriptRequest(BaseModel):
    raw_text: str = Field(..., description="Nội dung bôi đen hoặc chủ đề do người dùng nhập")
    aspect_ratio: str = Field("9:16", description="Tỉ lệ video: '9:16' hoặc '16:9'")
    style: str = Field("pixar", description="Phong cách ảnh: pixar, cinematic, anime, educational, cyberpunk")
    language: str = Field("vi", description="Ngôn ngữ: 'vi' hoặc 'en'")
    voice_gender: str = Field("female", description="'female' hoặc 'male'")


class GenerateImageRequest(BaseModel):
    prompt: str = Field(..., description="Prompt tiếng Anh mô tả chi tiết hình ảnh")
    aspect_ratio: str = Field("9:16", description="Tỉ lệ ảnh: '9:16', '16:9' hoặc '1:1'")
    scene_index: int = Field(1, description="Số thứ tự phân cảnh")


class SceneItem(BaseModel):
    scene_index: int
    display_title: str
    voiceover: str
    image_prompt: str
    image_path: Optional[str] = None
    estimated_duration: Optional[float] = 6.0


class RenderVideoRequest(BaseModel):
    title: str = Field("My Awesome Video", description="Tên video")
    aspect_ratio: str = Field("9:16", description="'9:16' hoặc '16:9'")
    voice_id: str = Field("vi-VN-HoaiMyNeural", description="Mã giọng đọc Edge-TTS")
    scenes: List[SceneItem] = Field(..., description="Danh sách các phân cảnh đã duyệt")


class OpenFolderRequest(BaseModel):
    path: Optional[str] = None


# ==============================================================================
# API ENDPOINTS
# ==============================================================================

@app.get("/")
def index():
    return {
        "status": "online",
        "service": "Chrome Video Automation Bridge Server",
        "version": "1.0.0"
    }


@app.get("/api/health")
def health_check():
    """Kiểm tra sức khỏe hệ thống và trạng thái API Key."""
    gemini_key = UniversalScriptPlanner.get_api_key()
    has_key = bool(gemini_key and len(gemini_key) > 10)
    return {
        "status": "ready" if has_key else "needs_api_key",
        "gemini_api_key_configured": has_key,
        "supported_ratios": ["9:16", "16:9", "1:1"],
        "supported_styles": list(UniversalScriptPlanner.STYLE_PROMPT_MAP.keys()),
        "output_directory": str(OUTPUT_DIR)
    }


@app.get("/api/voices")
def get_voices():
    """Danh sách các giọng đọc đề xuất."""
    return [
        {"id": "vi-VN-HoaiMyNeural", "name": "Hoài My (Nữ VN - Truyền cảm, ngọt ngào)", "lang": "vi", "gender": "female"},
        {"id": "vi-VN-NamMinhNeural", "name": "Nam Minh (Nam VN - Trầm ấm, thời sự)", "lang": "vi", "gender": "male"},
        {"id": "en-US-AnaNeural", "name": "Ana (Nữ Mỹ - Vui tươi, mầm non, hoạt họa)", "lang": "en", "gender": "female"},
        {"id": "en-US-ChristopherNeural", "name": "Christopher (Nam Mỹ - Tự nhiên, tài liệu)", "lang": "en", "gender": "male"},
        {"id": "en-US-JennyNeural", "name": "Jenny (Nữ Mỹ - Chuẩn tin tức)", "lang": "en", "gender": "female"}
    ]


@app.post("/api/plan-script")
def plan_script(req: PlanScriptRequest):
    """Tiếp nhận văn bản thô và chuyển thành kịch bản phân cảnh chi tiết."""
    if not req.raw_text.strip():
        raise HTTPException(status_code=400, detail="Nội dung đầu vào không được để trống.")

    script_data = UniversalScriptPlanner.plan_script(
        raw_text=req.raw_text,
        aspect_ratio=req.aspect_ratio,
        style_key=req.style,
        language=req.language,
        voice_gender=req.voice_gender
    )
    return script_data


@app.post("/api/generate-scene-image")
def generate_scene_image(req: GenerateImageRequest):
    """Vẽ ảnh AI đơn lẻ cho một phân cảnh cụ thể bằng Imagen 3."""
    img_name = f"scene_{req.scene_index}_{uuid.uuid4().hex[:8]}.png"
    save_path = TEMP_IMG_DIR / img_name

    success = KidsImageAIEngine.generate_image(
        subject="Scene visual",
        output_path=save_path,
        custom_prompt=req.prompt,
        aspect_ratio=req.aspect_ratio
    )

    if not success or not save_path.is_file():
        # Fallback tạo ảnh placeholder nghệ thuật nếu không có mạng/quota
        from PIL import Image, ImageDraw, ImageFont
        w, h = (1080, 1920) if req.aspect_ratio == "9:16" else (1920, 1080)
        im = Image.new("RGB", (w, h), (30, 41, 59))
        d = ImageDraw.Draw(im)
        font = UniversalVideoComposer._get_font(42, bold=True)
        txt = f"Preview: Scene {req.scene_index}"
        bbox = d.textbbox((0, 0), txt, font=font)
        d.text(((w - (bbox[2] - bbox[0])) // 2, h // 2), txt, font=font, fill=(251, 191, 36))
        im.save(save_path)

    # Đọc ảnh thành base64 để extension hiển thị ngay lập tức
    with open(save_path, "rb") as f:
        b64_str = base64.b64encode(f.read()).decode("utf-8")

    return {
        "success": True,
        "image_path": str(save_path),
        "image_base64": f"data:image/png;base64,{b64_str}"
    }


def _background_render_worker(task_id: str, req: RenderVideoRequest):
    """Tiến trình chạy ngầm tạo video toàn diện."""
    task = TASKS[task_id]
    task["status"] = "running"
    task["progress"] = 5
    task["message"] = "Đang kiểm tra và chuẩn bị hình ảnh các phân cảnh..."

    try:
        scenes_to_process = []
        total_sc = len(req.scenes)

        for i, sc in enumerate(req.scenes, start=1):
            pct = 5 + int((i / total_sc) * 35)
            img_path = Path(sc.image_path) if sc.image_path else None

            # Nếu chưa có ảnh thì gọi Imagen 3 vẽ tự động
            if not img_path or not img_path.is_file():
                task["message"] = f"Đang vẽ ảnh AI phân cảnh {i}/{total_sc}..."
                task["progress"] = pct
                img_file = TEMP_IMG_DIR / f"task_{task_id}_sc_{i}.png"
                success = KidsImageAIEngine.generate_image(
                    subject=sc.display_title,
                    output_path=img_file,
                    custom_prompt=sc.image_prompt,
                    aspect_ratio=req.aspect_ratio
                )
                if not success or not img_file.is_file():
                    # Tạo ảnh đệm
                    w, h = (1080, 1920) if req.aspect_ratio == "9:16" else (1920, 1080)
                    from PIL import Image, ImageDraw
                    im = Image.new("RGB", (w, h), (15, 23, 42))
                    d = ImageDraw.Draw(im)
                    font = UniversalVideoComposer._get_font(40, bold=True)
                    d.text((50, h // 2), f"Scene {i}: {sc.display_title}", font=font, fill=(251, 191, 36))
                    im.save(img_file)
                img_path = img_file

            scenes_to_process.append({
                "scene_index": i,
                "display_title": sc.display_title,
                "voiceover": sc.voiceover,
                "image_path": str(img_path)
            })

        # Tiến hành dựng video với FFmpeg/MoviePy
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        safe_title = "".join(c for c in req.title if c.isalnum() or c in (" ", "_", "-")).strip()[:25]
        safe_title = safe_title.replace(" ", "_") or "video"
        out_filename = f"{safe_title}_{timestamp}.mp4"
        out_path = OUTPUT_DIR / out_filename

        def progress_cb(pct: int, msg: str):
            # Quy đổi tiến trình từ 40% -> 99%
            scaled_pct = 40 + int(pct * 0.58)
            task["progress"] = min(scaled_pct, 99)
            task["message"] = msg

        UniversalVideoComposer.compose_video(
            scenes=scenes_to_process,
            aspect_ratio=req.aspect_ratio,
            voice_id=req.voice_id,
            output_file=out_path,
            progress_callback=progress_cb
        )

        task["status"] = "done"
        task["progress"] = 100
        task["message"] = "Xuất video hoàn tất thành công!"
        task["output_file"] = str(out_path)
        task["video_url"] = f"http://127.0.0.1:8000/api/videos/{out_filename}"

    except Exception as e:
        task["status"] = "error"
        task["message"] = f"Lỗi trong quá trình dựng video: {str(e)}"
        print(f"  [X] Task {task_id} failed: {e}")


def cleanup_old_temp_files(max_age_hours: int = 24):
    """Tự động dọn dẹp các file ảnh/audio nháp cũ hơn 24 giờ để tránh đầy ổ cứng."""
    now = time.time()
    cutoff = now - (max_age_hours * 3600)
    for folder in [TEMP_IMG_DIR, ROOT_DIR / "temp_build" / "ext_temp"]:
        if folder.exists():
            for item in folder.glob("*.*"):
                try:
                    if item.is_file() and item.stat().st_mtime < cutoff:
                        item.unlink()
                except Exception:
                    pass


@app.on_event("startup")
def on_startup():
    """Chạy khi server khởi động: dọn dẹp file nháp cũ."""
    cleanup_old_temp_files(max_age_hours=24)


@app.post("/api/render-video")
def render_video(req: RenderVideoRequest):
    """Bắt đầu tiến trình dựng video không khóa giao diện."""
    if not req.scenes:
        raise HTTPException(status_code=400, detail="Không có phân cảnh nào để dựng video.")

    # Kiểm tra tải: tránh bấm liên tục khiến nhiều luồng render đè lên nhau gây quá tải GPU/CPU
    active_tasks = [t for t in TASKS.values() if t.get("status") in ("running", "queued")]
    if len(active_tasks) >= 2:
        raise HTTPException(
            status_code=429,
            detail="Hệ thống đang dựng một video khác. Vui lòng chờ video hiện tại hoàn tất!"
        )

    task_id = f"task_{int(time.time())}_{uuid.uuid4().hex[:6]}"
    TASKS[task_id] = {
        "task_id": task_id,
        "title": req.title,
        "status": "queued",
        "progress": 0,
        "message": "Đã đưa vào hàng đợi xử lý...",
        "created_at": time.time(),
        "output_file": None,
        "video_url": None
    }

    # Chạy worker trong luồng ngầm độc lập
    worker_thread = threading.Thread(
        target=_background_render_worker,
        args=(task_id, req),
        daemon=True
    )
    worker_thread.start()

    return {
        "success": True,
        "task_id": task_id,
        "status": "queued",
        "message": "Tiến trình sản xuất video đã bắt đầu."
    }


@app.get("/api/tasks/{task_id}/progress")
def get_task_progress(task_id: str):
    """Lấy thông tin tiến độ của một tác vụ."""
    task = TASKS.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Không tìm thấy tác vụ.")
    return task


@app.get("/api/videos/{filename}")
def serve_video(filename: str):
    """Phục vụ file video trực tiếp để xem trước trên trình duyệt (Chống Path Traversal)."""
    clean_name = os.path.basename(filename)
    video_path = (OUTPUT_DIR / clean_name).resolve()

    # Kiểm tra an toàn: chỉ cho phép đọc file nằm đúng bên trong OUTPUT_DIR
    out_dir_resolved = OUTPUT_DIR.resolve()
    try:
        if not video_path.is_relative_to(out_dir_resolved) or not video_path.is_file():
            raise HTTPException(status_code=404, detail="File video không tồn tại.")
    except AttributeError:
        if not str(video_path).startswith(str(out_dir_resolved)) or not video_path.is_file():
            raise HTTPException(status_code=404, detail="File video không tồn tại.")

    return FileResponse(path=str(video_path), media_type="video/mp4", filename=clean_name)


@app.post("/api/open-folder")
def open_folder(req: Optional[OpenFolderRequest] = None):
    """Mở thư mục chứa video trên Windows Explorer (Chống mở đường dẫn nhạy cảm)."""
    target_path = OUTPUT_DIR.resolve()
    if req and req.path:
        requested = Path(req.path).resolve()
        # Chỉ cho phép mở thư mục con thuộc dự án
        if str(requested).startswith(str(ROOT_DIR.resolve())) and requested.is_dir():
            target_path = requested

    try:
        if sys.platform == "win32":
            subprocess.Popen(["explorer", str(target_path)])
        return {"success": True, "message": f"Đã mở thư mục {target_path}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


if __name__ == "__main__":
    import uvicorn
    print("\n==================================================================")
    print("  🚀 CHROME VIDEO AUTOMATION BRIDGE SERVER ĐANG KHỞI ĐỘNG...")
    print("  🌐 Địa chỉ: http://127.0.0.1:8000")
    print("  📚 Swagger Docs: http://127.0.0.1:8000/docs")
    print("==================================================================\n")
    uvicorn.run("server_extension:app", host="127.0.0.1", port=8000, reload=False)
