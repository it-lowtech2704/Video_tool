# -*- coding: utf-8 -*-
"""
SEO & METADATA ENGINE: High-Ranking YouTube Shorts & TikTok Post Kit
====================================================================
Tự động sản sinh Tiêu đề (Title), Mô tả (Description), Mốc thời gian (Timestamps),
Hashtags chuẩn viral và Danh sách Thẻ (Tags) tối ưu thuật toán tìm kiếm YouTube Kids.
"""

from pathlib import Path
from typing import Dict, Any, List


class YouTubeKidsSEO:
    """Bộ tối ưu hóa SEO YouTube Shorts & TikTok giúp video tăng đề xuất và lượt xem."""

    # Từ khóa xu hướng tìm kiếm hàng đầu cho từng chủ đề (High Volume Search Keywords)
    KEYWORD_POOLS = {
        "animals": {
            "hook": "Can you make animal sounds? 🐾",
            "desc_intro": "Learn cute animal names, spelling, and their funny sounds in English!",
            "tags": "animals for kids, farm animals, learn english for toddlers, animal sounds, cat dog duck cow, preschool vocabulary, phonics for kids, youtube kids, cocomelon, esl kids"
        },
        "occupations": {
            "hook": "Who helps our community? 👷",
            "desc_intro": "Discover amazing community helpers and careers! Learn what doctors, teachers, firefighters, and police officers do!",
            "tags": "community helpers for kids, jobs and occupations, doctor teacher firefighter police, jobs for kids, toddler learning, preschool jobs, kindergarten social studies, esl english"
        },
        "numbers": {
            "hook": "Let's count together! 🔢",
            "desc_intro": "Counting is so much fun! Learn numbers 1 to 4 with colorful toys, apples, and balloons in English!",
            "tags": "counting numbers for kids, learn to count, numbers 1 to 10, preschool math, counting for toddlers, baby numbers, educational videos for kids, nursery rhymes, cocomelon"
        },
        "alphabet": {
            "hook": "Sing and learn your ABCs! 🔤",
            "desc_intro": "Phonics fun from A to Z! Learn letters, phonetic sounds, and vocabulary words with fun animations!",
            "tags": "abc phonics, alphabet for kids, learn letters, letter sounds, abc song, phonics song, preschool reading, kindergarten phonics, english for kids"
        },
        "vehicles": {
            "hook": "Vroom vroom! Beep beep! 🚗",
            "desc_intro": "Explore exciting vehicles on the go! Watch cars, school buses, trains, and bicycles in action!",
            "tags": "vehicles for kids, cars for toddlers, wheels on the bus, train for kids, fire truck, police car, transportation for kids, street vehicles, toddler toys"
        },
        "colors": {
            "hook": "Look at all the beautiful colors! 🎨",
            "desc_intro": "Magic colors all around us! Learn Red, Blue, Yellow, and Green with sweet fruits and happy animals!",
            "tags": "learn colors for kids, colors song, red blue yellow green, color recognition, preschool colors, toddler colors, baby sensory video, colorful cartoon"
        },
        "fruits": {
            "hook": "Yummy, juicy fruits for baby! 🍎",
            "desc_intro": "Discover healthy and delicious fruits! Learn spelling and names of apples, bananas, oranges, and strawberries!",
            "tags": "fruits for kids, learn fruits, healthy food for toddlers, apple banana orange strawberry, preschool fruits, fruit spelling, vocabulary for kids, esl food"
        }
    }

    @classmethod
    def generate_post_kit(
        cls,
        series_id: str,
        series_name: str,
        episode_num: int,
        episode_title: str,
        scenes: List[Dict[str, Any]],
        video_filename: str,
        output_txt_path: Path
    ) -> Dict[str, str]:
        """Tạo trọn bộ Title, Description, Hashtags và lưu ra file text note."""
        pool = cls.KEYWORD_POOLS.get(series_id, cls.KEYWORD_POOLS["animals"])

        # Danh sách từ vựng chính
        words = [sc.get("word", "").upper() for sc in scenes if sc.get("word")]
        words_str = ", ".join(words)

        # 1. TIÊU ĐỀ (TITLE) - Động theo từng tập, có Emojis + Danh sách từ + #Shorts
        # Công thức: [Tiêu đề riêng của tập] for Kids! [Emoji] Learn [Từ vựng] #Shorts
        icons = {
            "animals": "🐾",
            "occupations": "⭐",
            "numbers": "🔢",
            "alphabet": "🔤",
            "vehicles": "🚗",
            "colors": "🎨",
            "fruits": "🍎"
        }
        icon = icons.get(series_id, "⭐")
        ep_clean_title = episode_title.strip() if episode_title else series_name
        title = f"{ep_clean_title} for Kids! {icon} Learn {words_str} #Shorts"

        # Rút ngắn nếu quá dài
        if len(title) > 95:
            title = title[:90].strip() + " #Shorts"

        # 2. TẠO MỐC THỜI GIAN (TIMESTAMPS / CHAPTERS) TĂNG XẾP HẠNG TÌM KIẾM
        timestamps_lines = []
        curr_sec = 0.0
        for sc in scenes:
            m = int(curr_sec // 60)
            s = int(curr_sec % 60)
            time_tag = f"{m}:{s:02d}"
            w = sc.get("word", "")
            d_title = sc.get("display_title", w)
            timestamps_lines.append(f"{time_tag} - {d_title}")
            curr_sec += float(sc.get("duration", 8.0))

        timestamps_block = "\n".join(timestamps_lines)

        # 3. MÔ TẢ (DESCRIPTION) CHUẨN THUẬT TOÁN ĐỀ XUẤT
        description = f"""{pool['hook']} {pool['desc_intro']}

In this fun preschool short, toddlers and kindergarten kids will learn: {words_str}!
Watch cute animated characters walk, drive, and swim while practicing American English phonics and vocabulary!

⏰ LESSON CHAPTERS & TIMESTAMPS:
{timestamps_block}

🌟 LEARNING BENEFITS FOR KIDS:
✔ Build natural American English listening & speaking skills
✔ Expand toddler & preschool vocabulary with fun animations
✔ Interactive "Listen & Repeat" to boost speech development

🔔 Subscribe for new fun learning shorts every day!
👍 Like & Share to support our educational channel!

#shorts #youtubeshorts #kidslearning #toddlerlearning #preschool #learnenglish #{series_id} #cocomelon #supersimplesongs #educationforkids
"""

        # 4. DANH SÁCH THẺ TỪ KHÓA (TAGS)
        tags = pool["tags"]

        # 5. GHI RA FILE TEXT NOTE ĐẦY ĐỦ CHO NGƯỜI DÙNG
        txt_content = f"""======================================================================
📺 BỘ DỮ LIỆU ĐĂNG YOUTUBE SHORTS & TIKTOK (UPLOAD KIT)
======================================================================
🎬 Tên file video: {video_filename}
📁 Danh mục: {series_name} (Tập {episode_num}: {episode_title})
💡 Mục tiêu: Tối ưu đề xuất YouTube Shorts, tăng tương tác và thời lượng xem.
======================================================================

----------------------------------------------------------------------
📌 1. TIÊU ĐỀ VIDEO (TITLE) - [Copy dòng dưới dán vào YouTube Studio]:
----------------------------------------------------------------------
{title}


----------------------------------------------------------------------
📝 2. MÔ TẢ VIDEO (DESCRIPTION) - [Copy toàn bộ đoạn dưới dán vào Mô tả]:
----------------------------------------------------------------------
{description.strip()}


----------------------------------------------------------------------
🏷️ 3. THẺ TỪ KHÓA (TAGS) - [Copy dán vào ô 'Thẻ' trong YouTube Studio]:
----------------------------------------------------------------------
{tags}

======================================================================
💡 MẸO ĐĂNG BÀI ĐẠT TRIỆU VIEW:
1. Đăng vào khung giờ vàng phụ huynh mở cho bé xem: 11h30 - 12h30 trưa hoặc 18h30 - 20h00 tối.
2. Giữ nguyên thẻ #Shorts trong tiêu đề để YouTube tự động phân phối vào luồng Shorts Feed.
3. Ghim bình luận đầu tiên (Pinned Comment): "Which one is your favorite? Tell us in the comments below! 👇"
======================================================================
"""

        output_txt_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_txt_path, "w", encoding="utf-8") as f:
            f.write(txt_content)

        try:
            print(f"  [+] Đã tạo file text note đăng YouTube Shorts: {output_txt_path.name}")
        except Exception:
            pass

        return {
            "title": title,
            "description": description.strip(),
            "tags": tags,
            "txt_path": str(output_txt_path)
        }
