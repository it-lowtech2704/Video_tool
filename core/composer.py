# -*- coding: utf-8 -*-
"""
COMPOSER ENGINE: High Performance Video Compilation & Metadata Traceability
==========================================================================
Dựng video hoàn chỉnh, lồng nhạc nền và lưu vết đầy đủ thông tin (meta.json)
để dễ dàng quản lý, kiểm tra và đăng tải lên mạng xã hội.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

try:
    from moviepy import (
        VideoClip,
        AudioFileClip,
        CompositeAudioClip,
        concatenate_videoclips
    )
    try:
        import moviepy.audio.fx as afx
    except ImportError:
        afx = None
except ImportError:
    from moviepy.editor import (
        VideoClip,
        AudioFileClip,
        CompositeAudioClip,
        concatenate_videoclips
    )
    try:
        import moviepy.audio.fx.all as afx
    except ImportError:
        afx = None


class KidsVideoComposer:
    """Bộ dựng video và ghi nhật ký thông tin video (Metadata Tracking)."""

    @classmethod
    def compose_and_save(
        cls,
        scene_clips: List[VideoClip],
        audio_paths: List[Path],
        output_video_path: Path,
        bgm_path: Optional[Path] = None,
        metadata: Optional[Dict[str, Any]] = None,
        motion_types: Optional[List[str]] = None,
        fps: int = 24
    ) -> Path:
        clips = []
        audio_clips_to_close = []

        print(f"\n[+] Đang ghép nối {len(scene_clips)} phân cảnh động & hòa âm hiệu ứng âm thanh (SFX)...")
        scenes_meta = metadata.get("scenes", []) if metadata else []
        for i, (clip, a_path) in enumerate(zip(scene_clips, audio_paths), start=1):
            m_type = motion_types[i - 1] if motion_types and i - 1 < len(motion_types) else "bounce"
            disp_title = scenes_meta[i - 1].get("display_title", "") if i - 1 < len(scenes_meta) else ""
            try:
                from core.audio_manager import AudioManager
                scene_audio = AudioManager.build_scene_composite_audio(
                    voice_path=a_path,
                    scene_duration=clip.duration,
                    motion_type=m_type,
                    scene_idx=i,
                    total_scenes=len(scene_clips),
                    display_title=disp_title
                )
            except Exception as e:
                scene_audio = AudioFileClip(str(a_path))

            audio_clips_to_close.append(scene_audio)

            if hasattr(clip, "with_audio"):
                clip_with_sound = clip.with_audio(scene_audio)
            else:
                clip_with_sound = clip.set_audio(scene_audio)

            clips.append(clip_with_sound)

        final_video = concatenate_videoclips(clips, method="compose")

        # Lồng nhạc nền đa chủ đề (BGM)
        if bgm_path and bgm_path.is_file():
            try:
                bgm_raw = AudioFileClip(str(bgm_path))
                if hasattr(bgm_raw, "with_volume_scaled"):
                    bgm_raw = bgm_raw.with_volume_scaled(0.14)
                elif hasattr(bgm_raw, "volumex"):
                    bgm_raw = bgm_raw.volumex(0.14)

                bgm_tracks = [final_video.audio]
                cur_bgm_t = 0.0
                v_dur = final_video.duration
                while cur_bgm_t < v_dur:
                    rem = v_dur - cur_bgm_t
                    if rem < bgm_raw.duration:
                        seg = bgm_raw.subclipped(0, rem) if hasattr(bgm_raw, "subclipped") else bgm_raw.subclip(0, rem)
                    else:
                        seg = bgm_raw
                    if hasattr(seg, "with_start"):
                        seg = seg.with_start(cur_bgm_t)
                    else:
                        seg = seg.set_start(cur_bgm_t)
                    bgm_tracks.append(seg)
                    audio_clips_to_close.append(seg)
                    cur_bgm_t += bgm_raw.duration

                combined_audio = CompositeAudioClip(bgm_tracks)
                if hasattr(final_video, "with_audio"):
                    final_video = final_video.with_audio(combined_audio)
                else:
                    final_video = final_video.set_audio(combined_audio)
                audio_clips_to_close.append(bgm_raw)
                print(f"  [✓] Đã hòa âm nhạc nền thiếu nhi ({bgm_path.name} @ 14% volume)")
            except Exception as e:
                print(f"  [!] Lưu ý BGM: {e}")

        output_video_path.parent.mkdir(parents=True, exist_ok=True)
        print(f"\n[+] Đang xuất video 1080x1920: {output_video_path.name}...")
        final_video.write_videofile(
            str(output_video_path),
            fps=fps,
            codec="libx264",
            audio_codec="aac",
            preset="medium"
        )

        final_duration = final_video.duration

        final_video.close()
        for c in clips:
            c.close()
        for a in audio_clips_to_close:
            a.close()

        # 4. CHUẨN HÓA ÂM LƯỢNG CHUẨN PHÁT THANH EBU R128 (-16 LUFS)
        cls.normalize_audio_ebu_r128(output_video_path)

        # Lưu vết Metadata chi tiết (meta.json) cùng thư mục
        if metadata is not None:
            meta_file = output_video_path.with_suffix(".json")
            metadata["duration_seconds"] = round(final_duration, 2)
            metadata["resolution"] = "1080x1920"
            metadata["fps"] = fps
            metadata["rendered_at"] = datetime.now().isoformat()
            metadata["video_file"] = output_video_path.name

            with open(meta_file, "w", encoding="utf-8") as f:
                json.dump(metadata, f, ensure_ascii=False, indent=2)

        return output_video_path

    @classmethod
    def normalize_audio_ebu_r128(cls, video_path: Path) -> Path:
        """
        Chuẩn hóa âm lượng EBU R128 (-16 LUFS, -1.5 dB True Peak).
        Đảm bảo âm thanh phát trên điện thoại di động to rõ, êm dịu, không chói gắt.
        """
        temp_normalized = video_path.with_name(f"{video_path.stem}_ebur128.mp4")
        try:
            import os
            import subprocess
            import imageio_ffmpeg
            ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
            cmd = [
                ffmpeg_exe, "-y",
                "-i", str(video_path),
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                "-c:v", "copy",
                "-c:a", "aac",
                "-b:a", "192k",
                "-loglevel", "error",
                str(temp_normalized)
            ]
            subprocess.run(cmd, check=True)
            if temp_normalized.is_file() and temp_normalized.stat().st_size > 1000:
                os.replace(temp_normalized, video_path)
                print(f"  [✓] Đã chuẩn hóa âm lượng theo chuẩn phát thanh EBU R128 (-16 LUFS)")
        except Exception as e:
            print(f"  [!] Lưu ý chuẩn hóa EBU R128: {e}")
            if temp_normalized.exists():
                try:
                    temp_normalized.unlink()
                except Exception:
                    pass
        return video_path

