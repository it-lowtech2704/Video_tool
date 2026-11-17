# -*- coding: utf-8 -*-
"""
AUDIO MANAGER & SOUND EFFECTS ENGINE
=====================================
Quản lý và tổng hợp hệ thống âm thanh phong phú cho video thiếu nhi:
1. Thư viện Hiệu ứng Âm thanh (SFX): Pop, Boing, Sparkle, Ding, Whoosh, Tada.
2. Bộ sưu tập Nhạc nền Đa chủ đề (BGM): Phù hợp từng series (Động vật, Xe cộ, Chữ số, Bảng chữ cái...).
3. Tự động hòa âm đa tầng (Multi-layer Audio Compositing) cho từng phân cảnh.
"""

import os
import sys
import wave
import math
import subprocess
from pathlib import Path
from typing import Dict, Any, List, Optional
import numpy as np

# Ensure UTF-8 output on Windows
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

try:
    import imageio_ffmpeg
    FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FFMPEG_EXE = "ffmpeg"

try:
    from moviepy import AudioFileClip, CompositeAudioClip
except ImportError:
    from moviepy.editor import AudioFileClip, CompositeAudioClip

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
AUDIO_DIR = WORKSPACE_DIR / "audio"
SFX_DIR = AUDIO_DIR / "sfx"
BGM_DIR = AUDIO_DIR / "bgm"

SAMPLE_RATE = 44100


class SoundSynthesizer:
    """Bộ tổng hợp sóng âm thanh đạt chuẩn CD (44.1kHz 16-bit PCM)."""

    @staticmethod
    def _save_wav(samples: np.ndarray, wav_path: Path):
        wav_path.parent.mkdir(parents=True, exist_ok=True)
        samples = np.clip(samples, -1.0, 1.0)
        int_samples = (samples * 32767).astype(np.int16)
        with wave.open(str(wav_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SAMPLE_RATE)
            wf.writeframes(int_samples.tobytes())

    @staticmethod
    def _wav_to_mp3(wav_path: Path, mp3_path: Path):
        try:
            cmd = [
                FFMPEG_EXE, "-y",
                "-i", str(wav_path),
                "-b:a", "192k",
                "-loglevel", "error",
                str(mp3_path)
            ]
            subprocess.run(cmd, check=True)
            if wav_path.exists():
                wav_path.unlink()
        except Exception:
            # Nếu chuyển mp3 gặp trục trặc, giữ lại file wav làm fallback
            pass

    @classmethod
    def synth_pop(cls, out_mp3: Path):
        """Tiếng Bong bóng Pop hoạt hình khi nhân vật xuất hiện."""
        dur = 0.16
        t = np.linspace(0, dur, int(SAMPLE_RATE * dur), False)
        freq = 320 + 1100 * (t / dur) ** 2.2
        phase = 2 * np.pi * np.cumsum(freq) / SAMPLE_RATE
        env = np.exp(-t * 30.0)
        wave_data = np.sin(phase) * env
        wav_p = out_mp3.with_suffix(".wav")
        cls._save_wav(wave_data, wav_p)
        cls._wav_to_mp3(wav_p, out_mp3)

    @classmethod
    def synth_boing(cls, out_mp3: Path):
        """Tiếng Lò xo Boing hoạt hình ngộ nghĩnh khi nhân vật nhảy nhót."""
        dur = 0.45
        t = np.linspace(0, dur, int(SAMPLE_RATE * dur), False)
        mod = np.sin(2 * np.pi * 18 * t) * 80 * np.exp(-t * 4.0)
        base_freq = 220 + 260 * (1 - np.exp(-t * 6.0))
        freq = base_freq + mod
        phase = 2 * np.pi * np.cumsum(freq) / SAMPLE_RATE
        env = np.exp(-t * 6.5)
        wave_data = np.sin(phase) * env * 0.95
        wav_p = out_mp3.with_suffix(".wav")
        cls._save_wav(wave_data, wav_p)
        cls._wav_to_mp3(wav_p, out_mp3)

    @classmethod
    def synth_ding(cls, out_mp3: Path):
        """Tiếng Chuông Ding ngân vang ngọt ngào khi phát âm đúng từ vựng."""
        dur = 0.8
        t = np.linspace(0, dur, int(SAMPLE_RATE * dur), False)
        f0 = 1046.50  # Nốt C6
        # Hài âm chuông kim loại
        s = (
            1.00 * np.sin(2 * np.pi * f0 * t) * np.exp(-t * 4.5) +
            0.45 * np.sin(2 * np.pi * f0 * 2.76 * t) * np.exp(-t * 7.0) +
            0.20 * np.sin(2 * np.pi * f0 * 5.40 * t) * np.exp(-t * 11.0)
        )
        wav_p = out_mp3.with_suffix(".wav")
        cls._save_wav(s * 0.85, wav_p)
        cls._wav_to_mp3(wav_p, out_mp3)

    @classmethod
    def synth_sparkle(cls, out_mp3: Path):
        """Tiếng Bụi phép thuật Sparkle lấp lánh (dãy nốt ngũ cung cao vút)."""
        dur = 0.65
        t_total = int(SAMPLE_RATE * dur)
        s = np.zeros(t_total)
        # Chuỗi nốt ngũ cung cao: C6, E6, G6, A6, C7, E7
        notes = [1046.5, 1318.5, 1567.9, 1760.0, 2093.0, 2637.0]
        step = int(SAMPLE_RATE * 0.08)
        note_dur = 0.22
        t_note = np.linspace(0, note_dur, int(SAMPLE_RATE * note_dur), False)
        note_env = np.exp(-t_note * 16.0)

        for i, f in enumerate(notes):
            start = i * step
            chunk = (np.sin(2 * np.pi * f * t_note) + 0.3 * np.sin(2 * np.pi * f * 2 * t_note)) * note_env
            end = min(t_total, start + len(chunk))
            s[start:end] += chunk[:end - start] * 0.55

        wav_p = out_mp3.with_suffix(".wav")
        cls._save_wav(s, wav_p)
        cls._wav_to_mp3(wav_p, out_mp3)

    @classmethod
    def synth_whoosh(cls, out_mp3: Path):
        """Tiếng Vút Whoosh nhẹ nhàng êm ái khi đổi phân cảnh."""
        dur = 0.32
        t = np.linspace(0, dur, int(SAMPLE_RATE * dur), False)
        # Tiếng gió lướt
        noise = np.random.uniform(-1, 1, len(t))
        # Lọc bao hình chuông
        env = np.sin(np.pi * (t / dur)) ** 2.5
        # Pitch sweep cho tiếng gió
        freq = 300 + 700 * np.sin(np.pi * (t / dur))
        s = (noise * 0.4 + 0.6 * np.sin(2 * np.pi * np.cumsum(freq) / SAMPLE_RATE)) * env * 0.75
        wav_p = out_mp3.with_suffix(".wav")
        cls._save_wav(s, wav_p)
        cls._wav_to_mp3(wav_p, out_mp3)

    @classmethod
    def synth_tada(cls, out_mp3: Path):
        """Tiếng Kèn Chiến thắng Ta-da! vui tươi kết thúc bài học."""
        dur = 1.0
        t_total = int(SAMPLE_RATE * dur)
        s = np.zeros(t_total)
        # Nốt chuẩn bị: G5 (0.18s), sau đó hợp âm C6 + E6 + G6 vang dội
        t_prep = np.linspace(0, 0.18, int(SAMPLE_RATE * 0.18), False)
        prep = np.sin(2 * np.pi * 783.99 * t_prep) * np.exp(-t_prep * 8.0) * 0.7
        s[:len(prep)] += prep

        start_chord = int(SAMPLE_RATE * 0.18)
        t_chord = np.linspace(0, 0.8, int(SAMPLE_RATE * 0.8), False)
        chord_env = np.exp(-t_chord * 3.2)
        chord = (
            0.50 * np.sin(2 * np.pi * 1046.50 * t_chord) +
            0.40 * np.sin(2 * np.pi * 1318.51 * t_chord) +
            0.35 * np.sin(2 * np.pi * 1567.98 * t_chord) +
            0.20 * np.sin(2 * np.pi * 2093.00 * t_chord)
        ) * chord_env
        end_chord = min(t_total, start_chord + len(chord))
        s[start_chord:end_chord] += chord[:end_chord - start_chord]

        wav_p = out_mp3.with_suffix(".wav")
        cls._save_wav(s * 0.85, wav_p)
        cls._wav_to_mp3(wav_p, out_mp3)


class BGMComposer:
    """Tự động sáng tác nhạc nền thiếu nhi đa chủ đề dạng chu kỳ tuần hoàn (Loopable)."""

    @staticmethod
    def _create_note(freq: float, duration: float, timbre: str = "xylophone") -> np.ndarray:
        t = np.linspace(0, duration, int(SAMPLE_RATE * duration), False)
        if timbre == "xylophone":
            # Tiếng phiến gỗ gõ: hài âm gắt nhẹ, tắt nhanh
            env = np.exp(-t * 9.0)
            return (
                0.80 * np.sin(2 * np.pi * freq * t) +
                0.35 * np.sin(2 * np.pi * freq * 2.76 * t) +
                0.15 * np.sin(2 * np.pi * freq * 5.4 * t)
            ) * env
        elif timbre == "marimba":
            # Tiếng gỗ trầm ấm
            env = np.exp(-t * 6.5)
            return (
                0.90 * np.sin(2 * np.pi * freq * t) +
                0.25 * np.sin(2 * np.pi * freq * 3.0 * t) +
                0.10 * np.sin(2 * np.pi * freq * 4.0 * t)
            ) * env
        elif timbre == "pizzicato":
            # Tiếng gảy dây đàn vui nhộn
            env = np.exp(-t * 8.0)
            return (
                0.70 * np.sin(2 * np.pi * freq * t) +
                0.30 * np.sin(2 * np.pi * freq * 2.0 * t) +
                0.20 * np.sin(2 * np.pi * freq * 3.0 * t) +
                0.10 * np.sin(2 * np.pi * freq * 4.0 * t)
            ) * env
        elif timbre == "glockenspiel":
            # Tiếng chuông lá kim loại lấp lánh
            env = np.exp(-t * 4.0)
            return (
                0.75 * np.sin(2 * np.pi * freq * t) +
                0.40 * np.sin(2 * np.pi * freq * 2.0 * t) +
                0.25 * np.sin(2 * np.pi * freq * 3.0 * t)
            ) * env
        else:
            # Sine tiêu chuẩn
            env = np.exp(-t * 5.0)
            return np.sin(2 * np.pi * freq * t) * env

    @classmethod
    def compose_track(
        cls,
        out_mp3: Path,
        bpm: int = 120,
        bars: int = 8,
        melody_timbre: str = "xylophone",
        bass_timbre: str = "pizzicato",
        scale: str = "major"
    ):
        """Soạn một bản nhạc nền vui tươi vòng lặp hoàn hảo (Loopable Track)."""
        beat_dur = 60.0 / bpm
        bar_dur = beat_dur * 4
        total_dur = bar_dur * bars
        total_samples = int(SAMPLE_RATE * total_dur)
        song = np.zeros(total_samples)

        # Tần số nốt cơ bản (C4 đến C6)
        freqs = {
            "C3": 130.81, "D3": 146.83, "E3": 164.81, "F3": 174.61, "G3": 196.00, "A3": 220.00, "B3": 246.94,
            "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.00, "A4": 440.00, "B4": 493.88,
            "C5": 523.25, "D5": 587.33, "E5": 659.25, "F5": 698.46, "G5": 783.99, "A5": 880.00, "B5": 987.77,
            "C6": 1046.50
        }

        # Vòng hợp âm cổ điển thiếu nhi: C - G - Am - F - C - G - F - C
        progression = [
            ("C3", ["C5", "E5", "G5", "E5"]),
            ("G3", ["B4", "D5", "G5", "D5"]),
            ("A3", ["C5", "E5", "A5", "E5"]),
            ("F3", ["A4", "C5", "F5", "C5"]),
            ("C3", ["G4", "C5", "E5", "G5"]),
            ("G3", ["D5", "G5", "B5", "G5"]),
            ("F3", ["C5", "F5", "A5", "F5"]),
            ("C3", ["E5", "G5", "C6", "G5"]),
        ]

        # 1. Thêm bè Bass (gõ nhịp 1 và 3 mỗi khuông)
        for bar_idx in range(bars):
            bass_note, _ = progression[bar_idx % len(progression)]
            for beat in [0, 2]:
                start_sec = bar_idx * bar_dur + beat * beat_dur
                start_idx = int(start_sec * SAMPLE_RATE)
                n_sample = cls._create_note(freqs[bass_note], beat_dur * 1.5, timbre=bass_timbre)
                end_idx = min(total_samples, start_idx + len(n_sample))
                song[start_idx:end_idx] += n_sample[:end_idx - start_idx] * 0.65

        # 2. Thêm bè Giai điệu Melody rộn rã
        for bar_idx in range(bars):
            _, mel_notes = progression[bar_idx % len(progression)]
            for beat_sub, m_note in enumerate(mel_notes):
                start_sec = bar_idx * bar_dur + beat_sub * beat_dur
                start_idx = int(start_sec * SAMPLE_RATE)
                n_sample = cls._create_note(freqs[m_note], beat_dur * 1.2, timbre=melody_timbre)
                end_idx = min(total_samples, start_idx + len(n_sample))
                song[start_idx:end_idx] += n_sample[:end_idx - start_idx] * 0.70

        # 3. Thêm nhịp gõ Woodblock vui tai
        for bar_idx in range(bars):
            for beat in range(4):
                start_sec = bar_idx * bar_dur + beat * beat_dur
                start_idx = int(start_sec * SAMPLE_RATE)
                wb_freq = 950 if beat % 2 == 0 else 1250
                n_sample = cls._create_note(wb_freq, 0.06, timbre="xylophone")
                end_idx = min(total_samples, start_idx + len(n_sample))
                song[start_idx:end_idx] += n_sample[:end_idx - start_idx] * 0.25

        wav_p = out_mp3.with_suffix(".wav")
        SoundSynthesizer._save_wav(song * 0.85, wav_p)
        SoundSynthesizer._wav_to_mp3(wav_p, out_mp3)


class AudioManager:
    """Quản lý toàn bộ tài nguyên âm thanh và tự động khởi tạo khi cần."""

    # Map từng chủ đề video với bản nhạc nền đặc trưng nhất (Thư viện Royalty-Free Studio sống động & vui nhộn)
    BGM_THEMES = {
        "animals": "bgm_monkeys_spinning.mp3",       # Monkeys Spinning Monkeys: Rộn ràng, vui tươi, số 1 viral động vật
        "vehicles": "bgm_meatball_parade.mp3",       # Meatball Parade: Nhạc hành khúc kèn đồng rộn rã cho xe cộ
        "numbers": "bgm_fluffing_duck.mp3",          # Fluffing a Duck: Hài hước, nảy tưng bừng đếm số
        "alphabet": "bgm_carefree_ukulele.mp3",      # Carefree: Ukulele huýt sáo ngập tràn ánh nắng học chữ
        "colors": "bgm_carefree_ukulele.mp3",        # Carefree: Trong trẻo, ấm áp cho sắc màu
        "fruits": "bgm_blue_feather.mp3",            # Blue Feather: Acoustic guitar ngọt ngào cho hoa quả
        "occupations": "bgm_scheming_weasel.mp3",    # Scheming Weasel: Hài hước, nhanh nhẹn cho nghề nghiệp
    }

    @classmethod
    def ensure_all_audio_assets(cls):
        """Tự động kiểm tra và sản xuất trọn bộ thư viện SFX & BGM nếu chưa có."""
        SFX_DIR.mkdir(parents=True, exist_ok=True)
        BGM_DIR.mkdir(parents=True, exist_ok=True)

        # 1. Sinh trọn bộ SFX
        sfx_recipes = {
            "pop.mp3": SoundSynthesizer.synth_pop,
            "boing.mp3": SoundSynthesizer.synth_boing,
            "ding.mp3": SoundSynthesizer.synth_ding,
            "sparkle.mp3": SoundSynthesizer.synth_sparkle,
            "whoosh.mp3": SoundSynthesizer.synth_whoosh,
            "tada.mp3": SoundSynthesizer.synth_tada,
        }

        for fname, synth_fn in sfx_recipes.items():
            mp3_p = SFX_DIR / fname
            if not mp3_p.is_file():
                try:
                    synth_fn(mp3_p)
                    print(f"  [+] Đã tạo SFX: {fname}")
                except Exception as e:
                    print(f"  [!] Lỗi tạo SFX {fname}: {e}")

        # 2. Sinh trọn bộ BGM theo chủ đề
        bgm_recipes = {
            "bgm_animals_farm.mp3": {"bpm": 124, "melody_timbre": "xylophone", "bass_timbre": "pizzicato"},
            "bgm_vehicles_adventure.mp3": {"bpm": 136, "melody_timbre": "marimba", "bass_timbre": "pizzicato"},
            "bgm_numbers_bounce.mp3": {"bpm": 128, "melody_timbre": "glockenspiel", "bass_timbre": "xylophone"},
            "bgm_alphabet_melody.mp3": {"bpm": 116, "melody_timbre": "glockenspiel", "bass_timbre": "pizzicato"},
            "bgm_colors_cheerful.mp3": {"bpm": 120, "melody_timbre": "xylophone", "bass_timbre": "pizzicato"},
            "bgm_fruits_sunny.mp3": {"bpm": 130, "melody_timbre": "marimba", "bass_timbre": "xylophone"},
            "bgm_occupations_march.mp3": {"bpm": 126, "melody_timbre": "xylophone", "bass_timbre": "marimba"},
        }

        for fname, cfg in bgm_recipes.items():
            bgm_p = BGM_DIR / fname
            if not bgm_p.is_file():
                try:
                    BGMComposer.compose_track(
                        out_mp3=bgm_p,
                        bpm=cfg["bpm"],
                        bars=8,
                        melody_timbre=cfg["melody_timbre"],
                        bass_timbre=cfg["bass_timbre"]
                    )
                    print(f"  [+] Đã soạn BGM: {fname} ({cfg['bpm']} BPM)")
                except Exception as e:
                    print(f"  [!] Lỗi tạo BGM {fname}: {e}")

    @classmethod
    def get_bgm_for_category(cls, category_id: str) -> Path:
        """Lấy file nhạc nền chuẩn nhất cho từng thể loại series."""
        cls.ensure_all_audio_assets()
        track_name = cls.BGM_THEMES.get(category_id, "bgm_animals_farm.mp3")
        target_path = BGM_DIR / track_name
        if target_path.is_file():
            return target_path

        # Fallback về nhạc nền mặc định
        default_p = AUDIO_DIR / "kids_toy_bgm.mp3"
        return default_p if default_p.is_file() else target_path

    @classmethod
    def get_sfx(cls, name: str) -> Optional[Path]:
        """Lấy đường dẫn file sound effect theo tên."""
        cls.ensure_all_audio_assets()
        p = SFX_DIR / f"{name}.mp3"
        if not p.is_file():
            p = SFX_DIR / f"{name}.wav"
        return p if p.is_file() else None

    @classmethod
    def build_scene_composite_audio(
        cls,
        voice_path: Path,
        scene_duration: float,
        motion_type: str = "bounce",
        scene_idx: int = 1,
        total_scenes: int = 4,
        display_title: str = ""
    ) -> CompositeAudioClip:
        """
        Hòa âm đa tầng sinh động cho 1 phân cảnh:
        - Giọng đọc mẫu chuẩn (100% Volume)
        - SFX mở màn (t=0.08s): Pop / Boing / Whoosh khi nhân vật xuất hiện
        - SFX Phonics Bouncing Chimes: Tiếng "Ding/Ting" nhẹ nhàng nảy đúng từng chữ cái và "Sparkle" khi hoàn thành từ
        - SFX kết thúc (ở cảnh cuối cùng): Tada! chiến thắng
        """
        audio_layers = []

        # 1. Giọng đọc chính (Bản xứ Mỹ)
        voice_clip = AudioFileClip(str(voice_path))
        audio_layers.append(voice_clip)

        # 2. SFX mở màn khi nhân vật nảy vào khung hình
        sfx_intro_name = "boing" if motion_type in ["bounce", "jump"] else ("whoosh" if motion_type in ["slide", "run"] else "pop")
        intro_sfx_p = cls.get_sfx(sfx_intro_name)
        if intro_sfx_p:
            try:
                sfx1 = AudioFileClip(str(intro_sfx_p))
                if hasattr(sfx1, "with_volume_scaled"):
                    sfx1 = sfx1.with_volume_scaled(0.55)
                elif hasattr(sfx1, "volumex"):
                    sfx1 = sfx1.volumex(0.55)

                if hasattr(sfx1, "with_start"):
                    sfx1 = sfx1.with_start(0.08)
                else:
                    sfx1 = sfx1.set_start(0.08)
                audio_layers.append(sfx1)
            except Exception:
                pass

        # 3. SFX Phonics Bouncing Chimes (Ting / Ding / Sparkle nảy đúng nhịp từng chữ cái)
        if display_title:
            try:
                from core.whisper_aligner import WhisperPhonicsAligner
                schedule = WhisperPhonicsAligner.get_phonics_bounce_schedule(
                    display_title=display_title,
                    audio_path=voice_path,
                    scene_duration=scene_duration
                )
                for item in schedule:
                    b_start = item["start"]
                    is_final = item.get("is_final", False)
                    sfx_name = "sparkle" if is_final else "ding"
                    chime_p = cls.get_sfx(sfx_name)
                    if chime_p and b_start + 0.35 < scene_duration:
                        sfx_c = AudioFileClip(str(chime_p))
                        vol = 0.35 if is_final else 0.25
                        if hasattr(sfx_c, "with_volume_scaled"):
                            sfx_c = sfx_c.with_volume_scaled(vol)
                        elif hasattr(sfx_c, "volumex"):
                            sfx_c = sfx_c.volumex(vol)

                        if hasattr(sfx_c, "with_start"):
                            sfx_c = sfx_c.with_start(b_start)
                        else:
                            sfx_c = sfx_c.set_start(b_start)
                        audio_layers.append(sfx_c)
            except Exception as e:
                print(f"  [!] Lưu ý SFX phonics: {e}")
        elif scene_duration > 1.8:
            mid_sfx_name = "sparkle" if (scene_idx % 2 == 0) else "ding"
            mid_sfx_p = cls.get_sfx(mid_sfx_name)
            if mid_sfx_p:
                try:
                    sfx2 = AudioFileClip(str(mid_sfx_p))
                    if hasattr(sfx2, "with_volume_scaled"):
                        sfx2 = sfx2.with_volume_scaled(0.35)
                    elif hasattr(sfx2, "volumex"):
                        sfx2 = sfx2.volumex(0.35)

                    start_time = min(scene_duration - 0.7, 1.25)
                    if hasattr(sfx2, "with_start"):
                        sfx2 = sfx2.with_start(start_time)
                    else:
                        sfx2 = sfx2.set_start(start_time)
                    audio_layers.append(sfx2)
                except Exception:
                    pass


        # 4. Nếu là cảnh cuối cùng của video: Thêm tiếng Tada! vui sướng
        if scene_idx == total_scenes:
            tada_p = cls.get_sfx("tada")
            if tada_p:
                try:
                    sfx3 = AudioFileClip(str(tada_p))
                    if hasattr(sfx3, "with_volume_scaled"):
                        sfx3 = sfx3.with_volume_scaled(0.50)
                    elif hasattr(sfx3, "volumex"):
                        sfx3 = sfx3.volumex(0.50)

                    tada_start = max(0.5, scene_duration - 1.1)
                    if hasattr(sfx3, "with_start"):
                        sfx3 = sfx3.with_start(tada_start)
                    else:
                        sfx3 = sfx3.set_start(tada_start)
                    audio_layers.append(sfx3)
                except Exception:
                    pass

        return CompositeAudioClip(audio_layers)


if __name__ == "__main__":
    print("Đang khởi tạo toàn bộ thư viện SFX & BGM...")
    AudioManager.ensure_all_audio_assets()
    print("Hoàn tất!")
