# -*- coding: utf-8 -*-
"""
STICKMAN STORYTELLING VIDEO ENGINE
==================================
Module độc lập tạo video Người Que (Smart Thinker) với:
- Đồ họa vector độ phân giải cao 1080x1920 (9:16 Shorts/Reels)
- Thẻ Infographic so sánh & thanh đo % tương tác
- Cử chỉ nhân vật linh hoạt (cầm cà phê, chỉ tay, gãi cằm, đúc kết)
- Phụ đề động Alex Hormozi an toàn tuyệt đối
- Tự động chuẩn hóa âm thanh EBU R128 (-14 LUFS)
"""

import os
import math
import json
import asyncio
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from moviepy import (
    VideoClip,
    AudioFileClip,
    CompositeAudioClip,
    concatenate_audioclips
)

ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_STICKMAN_DIR = ROOT_DIR / "output" / "series_stickman"
OUTPUT_STICKMAN_DIR.mkdir(parents=True, exist_ok=True)

W, H = 1080, 1920

# Fonts
FONT_HEAD = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 32)
FONT_CARD_TITLE = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 26)
FONT_CARD_TEXT = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 22)
FONT_CARD_BOLD = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 23)
FONT_PILL = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 24)
FONT_SUB = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 48)

THEME_COLORS = {
    "success": (40, 167, 69, 255),
    "danger": (220, 53, 69, 255),
    "primary": (0, 123, 255, 255),
    "neutral": (44, 62, 80, 255)
}

def make_studio_bg() -> Image.Image:
    """Tạo phông nền ánh sáng studio ấm áp tối giản."""
    bg = Image.new("RGBA", (W, H), (247, 245, 240, 255))
    draw = ImageDraw.Draw(bg)
    floor_y = 1380
    draw.rectangle([0, floor_y, W, H], fill=(238, 235, 227, 255))
    draw.line([(0, floor_y), (W, floor_y)], fill=(215, 210, 200, 255), width=2)
    
    light = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ldraw = ImageDraw.Draw(light)
    for r in range(850, 0, -25):
        alpha = int(35 * (1.0 - (r / 850.0)**1.3))
        ldraw.ellipse([W//2 - r, 700 - r, W//2 + r, 700 + r], fill=(255, 255, 255, alpha))
    light = light.filter(ImageFilter.GaussianBlur(30))
    return Image.alpha_composite(bg, light)

BG_STUDIO = make_studio_bg()

def draw_smart_thinker(draw: ImageDraw.ImageDraw, cx: int, cy: int, arm_pose: str = "coffee", scale: float = 1.05):
    """Vẽ nhân vật Người Que Trí Tuệ (Smart Thinker)."""
    hx = cx
    hy = cy
    hr = int(105 * scale)
    foot_y = int(cy + 420 * scale)
    
    # Bóng sàn
    draw.ellipse([hx - int(130*scale), foot_y - 12, hx + int(130*scale), foot_y + 12], fill=(210, 205, 195, 180))
    
    # Chân
    draw.line([(hx - 28, hy + 210), (hx - 35, foot_y)], fill=(32, 38, 46, 255), width=int(12*scale))
    draw.line([(hx + 28, hy + 210), (hx + 38, foot_y)], fill=(32, 38, 46, 255), width=int(12*scale))
    # Giày sneakers
    draw.rounded_rectangle([hx - 55, foot_y - 10, hx - 15, foot_y + 8], radius=6, fill=(255, 255, 255, 255), outline=(32, 38, 46, 255), width=3)
    draw.rounded_rectangle([hx + 18, foot_y - 10, hx + 58, foot_y + 8], radius=6, fill=(255, 255, 255, 255), outline=(32, 38, 46, 255), width=3)
    
    # Thân áo hoodie Navy
    tx1, ty1, tx2, ty2 = hx - int(78*scale), hy + int(72*scale), hx + int(78*scale), hy + int(232*scale)
    draw.rounded_rectangle([tx1, ty1, tx2, ty2], radius=int(32*scale), fill=(44, 62, 80, 255), outline=(20, 24, 28, 255), width=int(8*scale))
    # Cổ áo xanh Sage
    draw.polygon([(hx - 24, ty1 + 2), (hx + 24, ty1 + 2), (hx, ty1 + 28)], fill=(116, 185, 155, 255))
    # Dây áo hoodie
    draw.line([(hx - 12, ty1 + 18), (hx - 14, ty1 + 65)], fill=(240, 240, 240, 255), width=3)
    draw.line([(hx + 12, ty1 + 18), (hx + 14, ty1 + 65)], fill=(240, 240, 240, 255), width=3)
    
    # Cử chỉ tay
    if arm_pose == "coffee":
        draw.arc([tx1 - 35, ty1 + 20, tx1 + 35, ty1 + 140], start=90, end=270, fill=(20, 24, 28, 255), width=int(8*scale))
        draw.line([(tx2 - 8, ty1 + 35), (hx + int(115*scale), ty1 + int(90*scale))], fill=(20, 24, 28, 255), width=int(8*scale))
        cpx, cpy = hx + int(120*scale), ty1 + int(85*scale)
        draw.polygon([(cpx - 14, cpy - 18), (cpx + 14, cpy - 18), (cpx + 10, cpy + 18), (cpx - 10, cpy + 18)], fill=(245, 240, 230, 255), outline=(20, 24, 28, 255), width=2)
        draw.rectangle([cpx - 11, cpy - 4, cpx + 11, cpy + 6], fill=(190, 140, 95, 255))
        
    elif arm_pose == "point_right":
        draw.arc([tx1 - 35, ty1 + 20, tx1 + 35, ty1 + 140], start=90, end=270, fill=(20, 24, 28, 255), width=int(8*scale))
        draw.line([(tx2 - 8, ty1 + 35), (hx + int(155*scale), ty1 + int(50*scale))], fill=(20, 24, 28, 255), width=int(8*scale))
        draw.ellipse([hx + int(148*scale), ty1 + int(42*scale), hx + int(168*scale), ty1 + int(62*scale)], fill=(20, 24, 28, 255))

    elif arm_pose == "chin_scratch":
        draw.line([(tx1 + 8, ty1 + 60), (hx, ty1 + 90)], fill=(20, 24, 28, 255), width=int(8*scale))
        draw.line([(tx2 - 8, ty1 + 50), (hx + int(45*scale), hy + int(40*scale))], fill=(20, 24, 28, 255), width=int(8*scale))
        draw.ellipse([hx + int(38*scale), hy + int(32*scale), hx + int(56*scale), hy + int(50*scale)], fill=(20, 24, 28, 255))

    else: # "open_palms"
        draw.line([(tx1 + 8, ty1 + 35), (hx - int(115*scale), ty1 + int(120*scale))], fill=(20, 24, 28, 255), width=int(8*scale))
        draw.ellipse([hx - int(125*scale), ty1 + int(112*scale), hx - int(105*scale), ty1 + int(132*scale)], fill=(20, 24, 28, 255))
        draw.line([(tx2 - 8, ty1 + 35), (hx + int(125*scale), ty1 + int(110*scale))], fill=(20, 24, 28, 255), width=int(8*scale))
        draw.ellipse([hx + int(118*scale), ty1 + int(102*scale), hx + int(138*scale), ty1 + int(122*scale)], fill=(20, 24, 28, 255))

    # Đầu tròn
    draw.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=(255, 255, 255, 255), outline=(20, 24, 28, 255), width=int(9*scale))
    
    # Mái tóc tỉa layer
    hair_poly = [
        (hx - hr + 12, hy - 25), (hx - hr + 5, hy - 90), (hx - 50, hy - hr - 12),
        (hx - 10, hy - hr + 5), (hx + 35, hy - hr - 8), (hx + hr - 10, hy - 65),
        (hx + hr - 20, hy - 15), (hx + 30, hy - 45), (hx - 20, hy - 40)
    ]
    draw.polygon(hair_poly, fill=(24, 28, 34, 255))
    
    # Kính tròn phản quang xanh dương
    gl_r = int(32 * scale)
    draw.ellipse([hx - 58 - gl_r, hy - gl_r + 2, hx - 58 + gl_r, hy + gl_r + 2], fill=(235, 248, 255, 180), outline=(24, 28, 34, 255), width=4)
    draw.line([hx - 70, hy - 10, hx - 48, hy + 12], fill=(255, 255, 255, 220), width=3)
    draw.ellipse([hx + 18 - gl_r, hy - gl_r + 2, hx + 18 + gl_r, hy + gl_r + 2], fill=(235, 248, 255, 180), outline=(24, 28, 34, 255), width=4)
    draw.line([hx + 6, hy - 10, hx + 28, hy + 12], fill=(255, 255, 255, 220), width=3)
    draw.line([(hx - 26, hy + 2), (hx - 14, hy + 2)], fill=(24, 28, 34, 255), width=4)
    
    # Ánh mắt & nụ cười nhẹ
    draw.ellipse([hx - 64, hy - 4, hx - 52, hy + 8], fill=(24, 28, 34, 255))
    draw.ellipse([hx + 12, hy - 4, hx + 24, hy + 8], fill=(24, 28, 34, 255))
    draw.arc([hx - 20, hy + 38, hx + 18, hy + 58], start=10, end=150, fill=(24, 28, 34, 255), width=5)

def render_stickman_topic(topic_data: dict, output_path: Optional[Path] = None) -> Path:
    """Render 1 video người que hoàn chỉnh từ dữ liệu topic."""
    topic_id = topic_data.get("id", "stickman_video")
    out_file = output_path or (OUTPUT_STICKMAN_DIR / topic_data.get("output_filename", f"{topic_id}.mp4"))
    
    # Audio cache directory
    audio_dir = ROOT_DIR / "scratch" / "experiments" / f"stickman_{topic_id}"
    audio_dir.mkdir(parents=True, exist_ok=True)
    
    scenes = topic_data.get("scenes", [])
    voice_files = []
    
    # Kiểm tra hoặc tạo audio cho từng scene
    for s_idx, scene in enumerate(scenes):
        v_path = audio_dir / f"voice_scene{s_idx + 1}.mp3"
        if not v_path.exists() or v_path.stat().st_size < 1000:
            print(f"Generating audio for scene {s_idx + 1}...")
            import edge_tts
            text = scene.get("voice_text", "")
            async def _gen():
                for attempt in range(5):
                    try:
                        await asyncio.sleep(1.0 + attempt * 1.5)
                        comm = edge_tts.Communicate(text, "vi-VN-NamMinhNeural")
                        await comm.save(str(v_path))
                        if v_path.exists() and v_path.stat().st_size > 1000:
                            break
                    except Exception:
                        pass
            asyncio.run(_gen())
        voice_files.append(str(v_path))
    
    voice_clips = [AudioFileClip(f) for f in voice_files]
    voice_durations = [c.duration for c in voice_clips]
    total_duration = sum(voice_durations)
    full_voice = concatenate_audioclips(voice_clips)

    # BGM
    bgm_path = ROOT_DIR / "audio" / "bgm" / "dark_academia_piano.mp3"
    raw_bgm = AudioFileClip(str(bgm_path))
    bgm_segments = []
    cur_bgm_t = 0.0
    while cur_bgm_t < total_duration:
        rem = total_duration - cur_bgm_t
        dur_to_take = min(rem, raw_bgm.duration)
        seg = raw_bgm.subclipped(0, dur_to_take).with_start(cur_bgm_t)
        bgm_segments.append(seg)
        cur_bgm_t += dur_to_take

    looped_bgm = CompositeAudioClip(bgm_segments).with_volume_scaled(0.16)
    boosted_voice = full_voice.with_volume_scaled(1.35)

    scene_starts = [0.0]
    for d in voice_durations[:-1]:
        scene_starts.append(scene_starts[-1] + d)

    # SFX
    sfx_clips = []
    pop_sfx = ROOT_DIR / "audio" / "sfx" / "pop.mp3"
    whoosh_sfx = ROOT_DIR / "audio" / "sfx" / "fast_swoosh.mp3"
    ding_sfx = ROOT_DIR / "audio" / "sfx" / "ding.mp3"

    for s_idx, st in enumerate(scene_starts):
        if s_idx > 0 and whoosh_sfx.exists():
            sfx_clips.append(AudioFileClip(str(whoosh_sfx)).with_start(max(0, st - 0.2)).with_volume_scaled(0.30))

    if pop_sfx.exists():
        sfx_clips.append(AudioFileClip(str(pop_sfx)).with_start(scene_starts[0] + 1.0).with_volume_scaled(0.45))
        sfx_clips.append(AudioFileClip(str(pop_sfx)).with_start(scene_starts[0] + 3.8).with_volume_scaled(0.45))
        sfx_clips.append(AudioFileClip(str(pop_sfx)).with_start(scene_starts[1] + 1.0).with_volume_scaled(0.45))
        sfx_clips.append(AudioFileClip(str(pop_sfx)).with_start(scene_starts[2] + 1.2).with_volume_scaled(0.45))

    if ding_sfx.exists():
        sfx_clips.append(AudioFileClip(str(ding_sfx)).with_start(scene_starts[-1] + 0.8).with_volume_scaled(0.50))

    final_audio = CompositeAudioClip([looped_bgm, boosted_voice] + sfx_clips)

    def get_scene_index_and_local_t(t):
        for i in range(len(voice_durations) - 1, -1, -1):
            if t >= scene_starts[i]:
                return i, t - scene_starts[i]
        return 0, t

    header_tag = topic_data.get("header_tag", "TÂM LÝ HỌC & PHÁT TRIỂN BẢN THÂN")

    def make_frame(t):
        scene_idx, local_t = get_scene_index_and_local_t(t)
        scene_dur = voice_durations[scene_idx]
        cur_scene = scenes[scene_idx]
        
        frame = BG_STUDIO.copy()
        fdraw = ImageDraw.Draw(frame)
        
        sway_y = int(3 * math.sin(local_t * 3.0))
        char_x = 250
        char_y = 860 + sway_y
        card_x = 450
        card_w = 570
        
        arm_pose = cur_scene.get("arm_pose", "coffee")
        draw_smart_thinker(fdraw, char_x, char_y, arm_pose=arm_pose, scale=1.05)
        
        # Render Cards
        cards = cur_scene.get("cards", [])
        for c in cards:
            c_type = c.get("type")
            appear_t = c.get("appear_t", 0.0)
            if local_t < appear_t:
                continue
                
            theme_color = THEME_COLORS.get(c.get("theme", "primary"), (0, 123, 255, 255))
            
            if c_type == "dual_top":
                c_y = 520
                fdraw.rounded_rectangle([card_x, c_y, card_x + card_w, c_y + 185], radius=18, fill=(255, 255, 255, 245), outline=theme_color, width=3)
                fdraw.text((card_x + 24, c_y + 18), c.get("title", ""), font=FONT_CARD_TITLE, fill=theme_color)
                lines = c.get("lines", [])
                for l_idx, line in enumerate(lines[:2]):
                    fdraw.text((card_x + 24, c_y + 66 + l_idx * 38), line, font=FONT_CARD_TEXT, fill=(70, 75, 85, 255))
                if c.get("badge"):
                    fdraw.text((card_x + 24, c_y + 142), c.get("badge"), font=FONT_PILL, fill=theme_color)
                    
            elif c_type == "dual_bottom":
                c_y = 745
                fdraw.rounded_rectangle([card_x, c_y, card_x + card_w, c_y + 190], radius=18, fill=(255, 255, 255, 245), outline=theme_color, width=3)
                fdraw.text((card_x + 24, c_y + 18), c.get("title", ""), font=FONT_CARD_TITLE, fill=theme_color)
                lines = c.get("lines", [])
                for l_idx, line in enumerate(lines[:2]):
                    fdraw.text((card_x + 24, c_y + 66 + l_idx * 38), line, font=FONT_CARD_TEXT, fill=(70, 75, 85, 255))
                if c.get("badge"):
                    fdraw.text((card_x + 24, c_y + 144), c.get("badge"), font=FONT_PILL, fill=theme_color)
                    
            elif c_type == "gauge":
                diag_y = 520
                fdraw.rounded_rectangle([card_x, diag_y, card_x + card_w, diag_y + 400], radius=20, fill=(255, 255, 255, 245), outline=theme_color, width=3)
                fdraw.text((card_x + 24, diag_y + 20), c.get("title", ""), font=FONT_CARD_TITLE, fill=theme_color)
                if c.get("subtitle"):
                    fdraw.text((card_x + 24, diag_y + 58), c.get("subtitle"), font=FONT_CARD_TEXT, fill=(130, 135, 145, 255))
                
                fdraw.text((card_x + 24, diag_y + 115), c.get("meter_label", "CHỈ SỐ:"), font=FONT_CARD_BOLD, fill=(40, 48, 58, 255))
                meter_w = 480
                meter_h = 28
                fdraw.rounded_rectangle([card_x + 24, diag_y + 155, card_x + 24 + meter_w, diag_y + 155 + meter_h], radius=14, fill=(235, 235, 235, 255), outline=(200, 200, 200, 255), width=2)
                target_pct = c.get("meter_pct", 90) / 100.0
                fill_pct = min(1.0, local_t / 3.0)
                curr_fill_w = int(meter_w * target_pct * fill_pct)
                if curr_fill_w > 0:
                    fdraw.rounded_rectangle([card_x + 24, diag_y + 155, card_x + 24 + curr_fill_w, diag_y + 155 + meter_h], radius=14, fill=theme_color)
                fdraw.text((card_x + 24 + meter_w - 75, diag_y + 115), f"{int(c.get('meter_pct', 90) * fill_pct)}%", font=FONT_CARD_BOLD, fill=theme_color)

                fdraw.line([(card_x + 24, diag_y + 215), (card_x + card_w - 24, diag_y + 215)], fill=(225, 220, 215, 255), width=2)
                if c.get("reason_title"):
                    fdraw.text((card_x + 24, diag_y + 235), c.get("reason_title"), font=FONT_CARD_BOLD, fill=(40, 48, 58, 255))
                lines = c.get("lines", [])
                for l_idx, line in enumerate(lines[:3]):
                    fdraw.text((card_x + 24, diag_y + 275 + l_idx * 36), line, font=FONT_CARD_TEXT if l_idx < 2 else FONT_CARD_BOLD, fill=(70, 75, 85, 255) if l_idx < 2 else theme_color)

        # Header Pill
        header_w, header_h = 860, 68
        hx_h = (W - header_w) // 2
        hy_h = 65
        fdraw.rounded_rectangle([hx_h, hy_h, hx_h + header_w, hy_h + header_h], radius=34, fill=(255, 255, 255, 245), outline=(215, 210, 200, 255), width=2)
        fdraw.ellipse([hx_h + 28, hy_h + 24, hx_h + 46, hy_h + 42], fill="#2C3E50")
        fdraw.text((hx_h + 62, hy_h + 14), header_tag, font=FONT_HEAD, fill=(40, 48, 58, 255))
        
        # Subtitles
        active_sub = ""
        sub_list = cur_scene.get("subtitles", [])
        for sub in sub_list:
            s_st = sub.get("start_pct", 0.0) * scene_dur
            s_et = sub.get("end_pct", 1.0) * scene_dur
            if s_st <= local_t < s_et:
                active_sub = sub.get("text", "")
                break
                
        if active_sub:
            sbox = FONT_SUB.getbbox(active_sub)
            sw = sbox[2] - sbox[0]
            sx = (W - sw) // 2
            sy = 1520
            pad_x, pad_y = 36, 16
            
            fdraw.rounded_rectangle(
                [sx - pad_x, sy - pad_y, sx + sw + pad_x, sy + 76 + pad_y],
                radius=24,
                fill=(24, 30, 38, 240),
                outline=(255, 215, 0, 220),
                width=2
            )
            for dx_s, dy_s in [(-2,-2), (2,-2), (-2,2), (2,2), (0,2), (0,-2), (2,0), (-2,0)]:
                fdraw.text((sx + dx_s, sy + dy_s), active_sub, font=FONT_SUB, fill="#000000")
            fdraw.text((sx, sy), active_sub, font=FONT_SUB, fill="#FFD700")

        return np.array(frame.convert("RGB"))

    print(f"Rendering Stickman Video: '{topic_data.get('title')}' ({total_duration:.2f}s)...")
    video_clip = VideoClip(make_frame, duration=total_duration)
    video_clip = video_clip.with_audio(final_audio)

    video_clip.write_videofile(
        str(out_file),
        fps=24,
        codec="libx264",
        audio_codec="aac",
        preset="fast",
        threads=4,
        logger=None
    )

    # Audio normalization EBU R128 (-14 LUFS)
    temp_boosted = out_file.parent / f"temp_norm_{out_file.name}"
    import imageio_ffmpeg, subprocess
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg_exe, "-y",
        "-i", str(out_file),
        "-af", "loudnorm=I=-14:TP=-1.0:LRA=9,volume=1.3",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", "48000",
        "-movflags", "+faststart",
        "-loglevel", "error",
        str(temp_boosted)
    ]
    subprocess.run(cmd, check=True)
    if temp_boosted.exists() and temp_boosted.stat().st_size > 1000:
        os.replace(temp_boosted, out_file)

    print(f"[✓ SUCCESS] Video ready: {out_file.name}")
    return out_file
