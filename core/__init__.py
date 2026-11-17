import sys
from pathlib import Path

# Cấu hình UTF-8 toàn cục cho Windows Console để ngăn chặn hoàn toàn lỗi UnicodeEncodeError (charmap / cp1252)
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
if hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = WORKSPACE_DIR / "data"
ASSETS_DIR = WORKSPACE_DIR / "assets" / "kids"
AUDIO_DIR = WORKSPACE_DIR / "audio"
OUTPUT_DIR = WORKSPACE_DIR / "output"
TEMP_DIR = WORKSPACE_DIR / "temp_build"
TRACKER_FILE = DATA_DIR / "kids_series_tracker.json"
if not TRACKER_FILE.is_file() and (WORKSPACE_DIR / "kids_series_tracker.json").is_file():
    TRACKER_FILE = WORKSPACE_DIR / "kids_series_tracker.json"
DASHBOARD_FILE = WORKSPACE_DIR / "dashboard_kids_series.html"
BGM_PATH = AUDIO_DIR / "kids_toy_bgm.mp3"

VOICE_CONFIGS = {
    "ana": "en-US-AnaNeural",                   # Bé gái Mỹ dễ thương, trong trẻo
    "emma": "en-US-EmmaNeural",                 # Cô giáo mầm non ấm áp
    "ava": "en-US-AvaNeural",                   # Hoạt bát, vui tươi
    "andrew": "en-US-AndrewNeural",             # Giọng nam kể chuyện
    "christopher": "en-US-ChristopherNeural",   # Giọng nam Mỹ trầm ấm, triết lý, điện ảnh (Stoic / Deep)
    "nam_minh": "vi-VN-NamMinhNeural"           # Giọng nam Việt trầm ấm, truyền cảm xúc
}
