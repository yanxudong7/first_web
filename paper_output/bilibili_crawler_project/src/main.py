# -*- coding: utf-8 -*-
"""
Bilibili Video Data Crawling System
====================================
Main entry point with three example use cases:
1. Single video full crawl
2. Keyword batch search
3. Paginated comment collection

Usage:
    python main.py              # Run single video crawl (default)
    python main.py --search     # Run batch search demo
    python main.py --comments   # Run comment collection demo
    python main.py --all        # Run all demos

Author: 颜旭东
Date:   2026-07
"""

import os
import sys
import json
import argparse

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from crawler import crawl_bilibili_video, batch_search, batch_comments
from modules.browser_manager import create_driver, is_driver_alive, safe_quit
from modules.api_collector import get_video_info_from_api


# ---- Demo Configuration ----
DEMO_VIDEO_URL = "https://www.bilibili.com/video/BV1GJ411x7h7"
DEMO_KEYWORDS = ["Python 爬虫", "Selenium 自动化", "B站 API"]
DEMO_BVID_FOR_COMMENTS = "BV1GJ411x7h7"


def run_single_video_demo():
    """Demo 1: Crawl a single video with API-first strategy."""
    print("\n" + "=" * 60)
    print("  DEMO 1: 单视频完整数据抓取")
    print("=" * 60)
    print(f"  Target: {DEMO_VIDEO_URL}\n")

    result = crawl_bilibili_video(DEMO_VIDEO_URL)

    if result:
        print("\n" + "-" * 40)
        print("  📊 采集结果摘要")
        print("-" * 40)
        fields = [
            ("标题", result.get("title")),
            ("UP 主", result.get("author")),
            ("播放量", f"{result.get('view', 0):,}"),
            ("点赞", f"{result.get('like', 0):,}"),
            ("投币", f"{result.get('coin', 0):,}"),
            ("收藏", f"{result.get('favorite', 0):,}"),
            ("弹幕", f"{result.get('danmaku', 0):,}"),
            ("评论", f"{result.get('reply', 0):,}"),
            ("数据来源", result.get("source")),
            ("采集时间", result.get("timestamp")),
        ]
        for label, value in fields:
            if value is not None:
                print(f"  {label:8s}: {value}")
        print(f"\n  ✅ 结果已保存至 data/output/bilibili_result.json")
    else:
        print("\n  ❌ 采集失败")

    return result


def run_search_demo():
    """Demo 2: Batch keyword search."""
    print("\n" + "=" * 60)
    print("  DEMO 2: 关键词批量搜索")
    print("=" * 60)
    print(f"  Keywords: {DEMO_KEYWORDS}\n")

    all_results = batch_search(DEMO_KEYWORDS, pages=1)

    for keyword, results in all_results.items():
        print(f"\n  🔍 '{keyword}' → {len(results)} 条结果")
        for i, item in enumerate(results[:3]):
            print(f"     {(i+1)}. {item.get('author')}: {item.get('title', '')[:40]}  ({item.get('play', 0):,} 播放)")

    return all_results


def run_comment_demo():
    """Demo 3: Comment collection."""
    print("\n" + "=" * 60)
    print("  DEMO 3: 分页评论抓取")
    print("=" * 60)
    print(f"  Target BV: {DEMO_BVID_FOR_COMMENTS}\n")

    comments = batch_comments(DEMO_BVID_FOR_COMMENTS, max_pages=2)

    print(f"\n  💬 共采集 {len(comments)} 条评论")
    for i, c in enumerate(comments[:5]):
        content = c.get("content", "")[:50]
        print(f"     {(i+1)}. {c.get('user')}: {content}  (👍 {c.get('like', 0)})")

    return comments


def main():
    parser = argparse.ArgumentParser(
        description="B站视频数据爬取系统 - Bilibili Video Data Crawling System"
    )
    parser.add_argument(
        "--search", action="store_true",
        help="Run batch keyword search demo"
    )
    parser.add_argument(
        "--comments", action="store_true",
        help="Run comment collection demo"
    )
    parser.add_argument(
        "--all", action="store_true",
        help="Run all demos"
    )
    parser.add_argument(
        "--url", type=str,
        help="Custom video URL for single crawl"
    )

    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("  🎬 B站视频数据爬取系统")
    print("  Based on Selenium & Bilibili Open API")
    print("  Author: 颜旭东  |  2026-07")
    print("=" * 60)

    run_all = args.all or (not args.search and not args.comments)

    if run_all or args.url:
        url = args.url or DEMO_VIDEO_URL
        run_single_video_demo() if not args.url else crawl_bilibili_video(url)

    if args.search or args.all:
        run_search_demo()

    if args.comments or args.all:
        run_comment_demo()

    print("\n" + "=" * 60)
    print("  ✅ 所有任务完成")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
