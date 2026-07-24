# -*- coding: utf-8 -*-
"""
DOM Parser Module - Selenium Fallback Data Collection
=====================================================
Provides browser-based DOM parsing as a fallback when API is unavailable.
Implements human-like browsing behavior to avoid detection.

Author: 颜旭东
"""

import time
import random
from typing import Dict, Optional, List
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from ..utils.bv_utils import extract_bvid
from ..utils.helpers import random_sleep, human_like_scroll


def get_video_info_from_page(
    driver: webdriver.Edge,
    video_url: str,
    scroll_times: int = 3,
) -> Optional[Dict]:
    """
    Extract video metadata from the rendered page DOM.
    Used as fallback when API collection fails.

    Args:
        driver: Active Edge WebDriver instance.
        video_url: Full Bilibili video URL.
        scroll_times: Number of scroll segments for human-like browsing.

    Returns:
        Dictionary with basic video info, or None on failure.
        Fields: title, author, bvid, url, source, timestamp
    """
    try:
        # Navigate to video page
        driver.get(video_url)

        # Wait for page load
        try:
            WebDriverWait(driver, 15).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
        except TimeoutException:
            pass

        # Human-like browsing simulation
        random_sleep(2, 5)
        human_like_scroll(driver, times=scroll_times)

        # ---- Extract Title (multiple XPath fallbacks) ----
        title = _extract_title(driver)

        # ---- Extract Author Name (multiple XPath fallbacks) ----
        author = _extract_author(driver)

        # ---- Extract BV number ----
        bvid = extract_bvid(video_url)
        if not bvid:
            bvid = extract_bvid(driver.current_url)

        result = {
            "title": title or "Unknown",
            "author": author or "Unknown",
            "bvid": bvid or "",
            "url": video_url,
            "source": "selenium_dom",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }

        print(f"[DOM] Extracted: title='{result['title']}', author='{result['author']}'")
        return result

    except Exception as e:
        print(f"[DOM ERROR] Page parsing failed: {e}")
        return None


def _extract_title(driver: webdriver.Edge) -> Optional[str]:
    """Extract video title with multiple XPath fallbacks."""
    title_xpaths = [
        '//h1[contains(@class, "video-title")]',
        '//h1[@data-title]',
        '//meta[@property="og:title"]',
        '//title',
    ]
    for xpath in title_xpaths:
        try:
            elem = driver.find_element(By.XPATH, xpath)
            if xpath.startswith('//meta'):
                title = elem.get_attribute("content")
            else:
                title = elem.text.strip() or elem.get_attribute("data-title")
            if title and len(title) > 2:
                return title
        except NoSuchElementException:
            continue
    return None


def _extract_author(driver: webdriver.Edge) -> Optional[str]:
    """Extract UP主 name with multiple XPath fallbacks."""
    author_xpaths = [
        '//a[contains(@class, "up-name")]',
        '//span[contains(@class, "up-name")]',
        '//meta[@name="author"]',
        '//a[@report-id="author"]',
        '//div[contains(@class, "up-detail")]//a[contains(@class, "name")]',
    ]
    for xpath in author_xpaths:
        try:
            elem = driver.find_element(By.XPATH, xpath)
            if xpath.startswith('//meta'):
                author = elem.get_attribute("content")
            else:
                author = elem.text.strip()
            if author and len(author) > 0:
                return author
        except NoSuchElementException:
            continue
    return None


def search_videos_from_page(
    driver: webdriver.Edge,
    keyword: str,
    max_results: int = 10,
) -> Optional[List[Dict]]:
    """
    Search videos via browser page rendering (fallback).

    Args:
        driver: Active Edge WebDriver instance.
        keyword: Search keyword.
        max_results: Maximum number of results to return.

    Returns:
        List of video info dicts.
    """
    try:
        search_url = f"https://search.bilibili.com/all?keyword={keyword}"
        driver.get(search_url)

        # Wait for results
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".video-list"))
            )
        except TimeoutException:
            pass

        human_like_scroll(driver, times=2)

        results = []
        items = driver.find_elements(By.CSS_SELECTOR, ".video-list-item")[:max_results]

        for item in items:
            try:
                title_elem = item.find_element(By.CSS_SELECTOR, ".title")
                title = title_elem.text.strip()
                bvid = extract_bvid(title_elem.get_attribute("href") or "")

                results.append({
                    "bvid": bvid or "",
                    "title": title,
                    "source": "selenium_search",
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                })
            except NoSuchElementException:
                continue

        return results if results else None

    except Exception as e:
        print(f"[DOM ERROR] Search failed: {e}")
        return None


if __name__ == "__main__":
    from src.modules.browser_manager import create_driver, safe_quit

    print("[TEST] Starting browser for DOM parsing...")
    driver = create_driver(headless=False)
    try:
        result = get_video_info_from_page(
            driver,
            "https://www.bilibili.com/video/BV1GJ411x7h7"
        )
        print(f"[TEST] Result: {result}")
    finally:
        safe_quit(driver)
