# -*- coding: utf-8 -*-
"""
STICKMAN PRODUCTION MANAGER
===========================
Bộ điều phối sản xuất video Người Que độc lập.
Đọc cấu hình từ stickman_topics.json và tự động render video theo yêu cầu.
"""

import sys
import json
import argparse
from pathlib import Path

# Đảm bảo in tiếng Việt có dấu
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from tools_stickman.stickman_engine import render_stickman_topic

CONFIG_FILE = ROOT_DIR / "data" / "stickman_topics.json"
if not CONFIG_FILE.is_file() and (Path(__file__).resolve().parent / "stickman_topics.json").is_file():
    CONFIG_FILE = Path(__file__).resolve().parent / "stickman_topics.json"

def load_topics():
    if not CONFIG_FILE.exists():
        print(f"[!] Không tìm thấy file {CONFIG_FILE.name}")
        return []
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("topics", [])

def list_topics():
    topics = load_topics()
    print("=" * 70)
    print("       DANH SÁCH CHỦ ĐỀ VIDEO NGƯỜI QUE (SMART THINKER)")
    print("=" * 70)
    for idx, t in enumerate(topics):
        status = t.get("status", "pending").upper()
        print(f"[{idx + 1}] ID: {t.get('id'):<25} | [{status}] {t.get('title')}")
    print("=" * 70)

def render_by_id(target_id: str):
    topics = load_topics()
    match = next((t for t in topics if t.get("id") == target_id), None)
    if not match:
        print(f"[!] Không tìm thấy chủ đề với ID: '{target_id}'")
        return False
    render_stickman_topic(match)
    return True

def main():
    parser = argparse.ArgumentParser(description="Stickman Video Generator")
    parser.add_argument("--list", action="store_true", help="Liệt kê danh sách chủ đề")
    parser.add_argument("--id", type=str, help="Render chủ đề theo ID")
    parser.add_argument("--all", action="store_true", help="Render tất cả chủ đề")
    args = parser.parse_args()

    if args.list or len(sys.argv) == 1:
        list_topics()
        if len(sys.argv) == 1:
            print("\n👉 Cách dùng:")
            print("   python tools_stickman/stickman_manager.py --id 5_second_rule")
            print("   python tools_stickman/stickman_manager.py --id dunning_kruger_effect")
            print("   python tools_stickman/stickman_manager.py --all")
        return

    if args.id:
        render_by_id(args.id)
    elif args.all:
        topics = load_topics()
        for t in topics:
            render_stickman_topic(t)

if __name__ == "__main__":
    main()
