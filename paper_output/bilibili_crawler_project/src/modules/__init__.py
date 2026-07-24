# -*- coding: utf-8 -*-
"""
Module Initialization
=====================
Author: 颜旭东
"""

from .browser_manager import create_driver, is_driver_alive, safe_quit, wait_for_login
from .api_collector import (
    get_video_info_from_api,
    search_videos as api_search_videos,
    get_comments,
    extract_aid_from_bvid,
)
from .dom_parser import get_video_info_from_page, search_videos_from_page

__all__ = [
    "create_driver",
    "is_driver_alive",
    "safe_quit",
    "wait_for_login",
    "get_video_info_from_api",
    "api_search_videos",
    "get_comments",
    "extract_aid_from_bvid",
    "get_video_info_from_page",
    "search_videos_from_page",
]
