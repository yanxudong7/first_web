# -*- coding: utf-8 -*-
"""
Helper Utilities Module
=======================
Human-like behavior simulation: random sleep, segmented scrolling, etc.

Author: 颜旭东
"""

import time
import random
from selenium import webdriver


def random_sleep(min_seconds: float = 1.0, max_seconds: float = 3.0):
    """
    Sleep for a random duration within the given range.
    Fixed-interval delays are easily detected by anti-crawling systems.

    Args:
        min_seconds: Minimum sleep duration.
        max_seconds: Maximum sleep duration.
    """
    duration = random.uniform(min_seconds, max_seconds)
    time.sleep(duration)


def human_like_scroll(
    driver: webdriver.Edge,
    times: int = 3,
    min_scroll: int = 300,
    max_scroll: int = 800,
    min_pause: float = 1.0,
    max_pause: float = 3.0,
):
    """
    Scroll the page in segments to simulate human browsing behavior.
    Avoids the mechanical pattern of scrolling to the bottom in one shot.

    Args:
        driver: Active Edge WebDriver instance.
        times: Number of scroll segments.
        min_scroll: Minimum scroll distance per segment (pixels).
        max_scroll: Maximum scroll distance per segment (pixels).
        min_pause: Minimum pause between scrolls (seconds).
        max_pause: Maximum pause between scrolls (seconds).
    """
    for i in range(times):
        scroll_distance = random.randint(min_scroll, max_scroll)
        driver.execute_script(f"window.scrollBy(0, {scroll_distance});")
        time.sleep(random.uniform(min_pause, max_pause))
        print(f"[SCROLL] Segment {i+1}/{times}: scrolled {scroll_distance}px")


def human_like_typing(element, text: str, min_delay: float = 0.05, max_delay: float = 0.2):
    """
    Type text character by character with random delays.
    Simulates human typing speed and rhythm.

    Args:
        element: Selenium WebElement to type into.
        text: Text to type.
        min_delay: Minimum delay between keystrokes.
        max_delay: Maximum delay between keystrokes.
    """
    for char in text:
        element.send_keys(char)
        time.sleep(random.uniform(min_delay, max_delay))
