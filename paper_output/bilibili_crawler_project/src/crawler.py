# -*- coding: utf-8 -*-
"""
Unified Crawler Entry Module
=============================
Provides the main crawl_bilibili_video() function that:
1. Tries API collection first
2. Falls back to Selenium DOM parsing on failure
3. Persists results to JSON
4. Ensures safe browser cleanup

Author: 颜旭东
"""

import json
import os
import sys
import time
from typing import Dict, Optional
from selenium import webdriver

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.browser_manager import create_driver, is_driver_alive, safe_quit
from modules.api_collector import (
    get_video_info_from_api,
    search_videos as api_search,
    get_comments,
)
from modules.dom_parser import get_video_info_from_page
from utils.bv_utils import extract_bvid, is_valid_bvid

# Default output path
DEFAULT_OUTPUT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "output", "bilibili_result.json"
)


def crawl_bilibili_video(
    video_url: str,
    output_path: str = None,
    user_data_dir: str = None,
    headless: bool = False,
    use_browser_fallback: bool = True,
) -> Optional[Dict]:
    """
    Unified crawler entry: fetch Bilibili video data with API-first strategy.

    Args:
        video_url: Full Bilibili video URL.
        output_path: Path to save JSON result. Defaults to data/output/bilibili_result.json.
        user_data_dir: Path to browser user data directory.
        headless: Run browser in headless mode.
        use_browser_fallback: Enable Selenium DOM fallback on API failure.

    Returns:
        Dictionary with video data, or None if all methods fail.
    """
    if output_path is None:
        output_path = DEFAULT_OUTPUT

    # --- Step 1: Extract BV number ---
    bvid = extract_bvid(video_url)
    if not bvid or not is_valid_bvid(bvid):
        print(f"[ERROR] Invalid video URL or BV number not found: {video_url}")
        return None
    print(f"[INFO] Extracted BV: {bvid}")

    # --- Step 2: Try API collection ---
    print("[INFO] Attempting API collection...")
    result = get_video_info_from_api(bvid)

    # --- Step 3: Fallback to Selenium DOM parsing ---
    if result is None and use_browser_fallback:
        print("[INFO] API failed, falling back to Selenium DOM parsing...")
        driver = None
        try:
            driver = create_driver(
                user_data_dir=user_data_dir,
                headless=headless,
            )
            result = get_video_info_from_page(driver, video_url)
        except Exception as e:
            print(f"[ERROR] Browser fallback failed: {e}")
        finally:
            safe_quit(driver)

    # --- Step 4: Save to JSON ---
    if result:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"[INFO] Result saved to: {output_path}")
    else:
        print("[ERROR] All collection methods failed.")

    return result


def batch_search(
    keywords: list,
    pages: int = 1,
    output_dir: str = None,
) -> Dict[str, list]:
    """
    Batch search multiple keywords via API.

    Args:
        keywords: List of search keywords.
        pages: Number of pages per keyword.
        output_dir: Directory to save results.

    Returns:
        Dictionary mapping keywords to search results.
    """
    if output_dir is None:
        output_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "data", "output"
        )

    all_results = {}
    for keyword in keywords:
        print(f"\n[INFO] Searching: '{keyword}'")
        results = []
        for page in range(1, pages + 1):
            page_results = api_search(keyword, page=page)
            if page_results:
                results.extend(page_results)
            else:
                break
        all_results[keyword] = results

        # Save individual keyword results
        safe_kw = keyword.replace(" ", "_").replace("/", "_")
        path = os.path.join(output_dir, f"search_{safe_kw}.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)

    return all_results


def batch_comments(
    bvid: str,
    max_pages: int = 5,
    output_dir: str = None,
    sort: int = 1,
) -> list:
    """
    Collect multiple pages of comments for a video.

    Args:
        bvid: Video BV number.
        max_pages: Maximum number of comment pages.
        output_dir: Directory to save results.
        sort: Sort order (0=time, 1=hot).

    Returns:
        List of all collected comments.
    """
    if output_dir is None:
        output_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "data", "output"
        )

    all_comments = []
    for page in range(1, max_pages + 1):
        print(f"[INFO] Fetching comments page {page}/{max_pages}...")
        comments = get_comments(bvid, page=page, sort=sort)
        if comments:
            all_comments.extend(comments)
        else:
            break

    # Save
    path = os.path.join(output_dir, f"comments_{bvid}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(all_comments, f, ensure_ascii=False, indent=2)
    print(f"[INFO] {len(all_comments)} comments saved to: {path}")

    return all_comments


if __name__ == "__main__":
    # Quick test
    test_url = "https://www.bilibili.com/video/BV1GJ411x7h7"
    result = crawl_bilibili_video(test_url)
    if result:
        print(f"\n[RESULT] Title: {result.get('title')}")
        print(f"[RESULT] Author: {result.get('author')}")
        print(f"[RESULT] Source: {result.get('source')}")
