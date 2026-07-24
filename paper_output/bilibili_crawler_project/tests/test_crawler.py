# -*- coding: utf-8 -*-
"""
Automated Test Suite for Bilibili Crawler System
================================================
Tests all core modules: BV utils, API collector, browser manager, crawler.

Author: 颜旭东
"""

import os
import sys
import json
import unittest

# Add project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from utils.bv_utils import extract_bvid, is_valid_bvid
from utils.helpers import random_sleep


class TestBVUtils(unittest.TestCase):
    """Test BV number extraction and validation."""

    def test_extract_bvid_from_full_url(self):
        url = "https://www.bilibili.com/video/BV1GJ411x7h7"
        self.assertEqual(extract_bvid(url), "BV1GJ411x7h7")

    def test_extract_bvid_with_params(self):
        url = "https://www.bilibili.com/BV1xx411c7mD?spm_id_from=333.337.0.0"
        self.assertEqual(extract_bvid(url), "BV1xx411c7mD")

    def test_extract_bvid_standalone(self):
        self.assertEqual(extract_bvid("BV1GJ411x7h7"), "BV1GJ411x7h7")

    def test_extract_bvid_not_found(self):
        self.assertIsNone(extract_bvid("not a valid url without bv"))

    def test_is_valid_bvid(self):
        self.assertTrue(is_valid_bvid("BV1GJ411x7h7"))
        self.assertFalse(is_valid_bvid(""))
        self.assertFalse(is_valid_bvid("AV12345"))
        self.assertFalse(is_valid_bvid(None))

    def test_extract_bvid_lowercase(self):
        self.assertEqual(extract_bvid("bv1gj411x7h7"), "BV1gj411x7h7")

    def test_is_valid_bvid_length(self):
        """BV number must be exactly 12 characters (BV + 10 alphanumeric)."""
        self.assertFalse(is_valid_bvid("BV123"))
        self.assertFalse(is_valid_bvid("BV1234567890123"))


class TestHelpers(unittest.TestCase):
    """Test helper utilities."""

    def test_random_sleep_runs(self):
        """random_sleep should execute without error."""
        try:
            random_sleep(0.1, 0.3)
        except Exception as e:
            self.fail(f"random_sleep raised {e}")

    def test_random_sleep_respects_range(self):
        """Sleep duration should be within range (test runs quickly)."""
        import time
        start = time.time()
        random_sleep(0.1, 0.2)
        elapsed = time.time() - start
        self.assertGreaterEqual(elapsed, 0.05)
        self.assertLessEqual(elapsed, 0.5)


class TestAPICollector(unittest.TestCase):
    """Test API collector functions (requires network)."""

    def test_get_video_info_success(self):
        """Test API collection for a known public video."""
        from modules.api_collector import get_video_info_from_api
        result = get_video_info_from_api("BV1GJ411x7h7")
        if result:  # May fail if network unavailable
            self.assertEqual(result["bvid"], "BV1GJ411x7h7")
            self.assertIn("title", result)
            self.assertIn("author", result)
            self.assertIn("view", result)
            self.assertEqual(result["source"], "api")
        else:
            self.skipTest("Network unavailable or API rate limited")

    def test_get_video_info_invalid_bv(self):
        """Test API with invalid BV number."""
        from modules.api_collector import get_video_info_from_api
        result = get_video_info_from_api("BV0000000000")
        self.assertIsNone(result)

    def test_extract_aid_from_bvid(self):
        """Test BV to aid conversion."""
        from modules.api_collector import extract_aid_from_bvid
        aid = extract_aid_from_bvid("BV1GJ411x7h7")
        if aid:
            self.assertIsInstance(aid, int)
        else:
            self.skipTest("Network unavailable")

    def test_search_videos(self):
        """Test keyword search."""
        from modules.api_collector import search_videos
        results = search_videos("Python", page=1, page_size=3)
        if results:
            self.assertIsInstance(results, list)
            self.assertGreater(len(results), 0)
            self.assertIn("bvid", results[0])
            self.assertIn("title", results[0])
        else:
            self.skipTest("Network unavailable")


class TestCrawler(unittest.TestCase):
    """Test unified crawler entry."""

    def test_crawl_bilibili_video(self):
        """Test full crawl pipeline."""
        from crawler import crawl_bilibili_video
        import tempfile
        output = os.path.join(tempfile.gettempdir(), "test_bilibili_result.json")
        result = crawl_bilibili_video(
            "https://www.bilibili.com/video/BV1GJ411x7h7",
            output_path=output,
            use_browser_fallback=False,
        )
        if result:
            self.assertIn("bvid", result)
            self.assertTrue(os.path.exists(output))
            os.remove(output)
        else:
            self.skipTest("Network unavailable")


class TestBrowserManager(unittest.TestCase):
    """Test browser manager (requires Edge browser)."""

    def test_create_driver_headless(self):
        """Test headless browser creation."""
        try:
            from modules.browser_manager import create_driver, is_driver_alive, safe_quit
            driver = create_driver(headless=True)
            self.assertTrue(is_driver_alive(driver))
            driver.get("https://www.bilibili.com/")
            safe_quit(driver)
        except Exception as e:
            self.skipTest(f"Edge browser not available: {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("  🧪 B站爬虫系统自动化测试")
    print("  Author: 颜旭东")
    print("=" * 60 + "\n")
    unittest.main(verbosity=2)
