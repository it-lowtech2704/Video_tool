# -*- coding: utf-8 -*-
"""
VOICE ENGINE (Giọng Đọc Bản Xứ Mỹ Chuẩn Mầm Non)
"""
import asyncio
from pathlib import Path
from typing import Tuple

try:
    from moviepy import AudioFileClip
except ImportError:
    from moviepy.editor import AudioFileClip

import edge_tts
from core import VOICE_CONFIGS


async def _synthesize_edge_tts(text: str, voice_name: str, out_file: Path) -> Path:
    """Gọi Edge TTS sinh file âm thanh giọng bản xứ Mỹ chuẩn."""
    communicate = edge_tts.Communicate(text, voice_name, rate="+0%", pitch="+2Hz")
    await communicate.save(str(out_file))
    return out_file


def get_audio_duration(file_path: Path) -> float:
    """Lấy thời lượng âm thanh chính xác."""
    try:
        clip = AudioFileClip(str(file_path))
        d = clip.duration
        clip.close()
        return d
    except Exception:
        return 4.5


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


def generate_speech(text: str, save_path: Path, voice_key: str = "ana") -> Tuple[Path, float]:
    """Sinh giọng đọc Edge TTS và trả về file kèm thời lượng."""
    save_path.parent.mkdir(parents=True, exist_ok=True)
    if not _is_online():
        import wave, struct
        fallback_wav = save_path.with_suffix(".wav")
        try:
            with wave.open(str(fallback_wav), "w") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(22050)
                samples = int(22050 * 4.0)
                wf.writeframes(struct.pack("<" + ("h" * samples), *([0] * samples)))
            return fallback_wav, 4.0
        except Exception:
            return save_path, 4.0

    voice_name = VOICE_CONFIGS.get(voice_key, VOICE_CONFIGS["ana"])
    try:
        asyncio.run(_synthesize_edge_tts(text, voice_name, save_path))
        dur = get_audio_duration(save_path)
        return save_path, dur
    except Exception as e:
        print(f"  [!] Edge-TTS retry: {e}")
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(_synthesize_edge_tts(text, voice_name, save_path))
            loop.close()
            return save_path, get_audio_duration(save_path)
        except Exception as e2:
            print(f"  [!] TTS failed: {e2}")
            return save_path, 4.0
