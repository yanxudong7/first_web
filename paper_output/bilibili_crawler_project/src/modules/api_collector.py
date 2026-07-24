# -*- coding: utf-8 -*-
"""
Bilibili API Collector Module
=================================
Provides high-speed data collection via Bilibili official open APIs.
- Video metadata (title, stats, author, etc.)
- Keyword search (paginated)
- Comment collection (paginated, level-1)

Author: 颜旭东
"""

import time
import requests
from typing import Dict, List, Optional


# ---- Constants ----
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0"
    ),
    "Referer": "https://www.bilibili.com/",
}

VIEW_API = "https://api.bilibili.com/x/web-interface/view"
SEARCH_API = "https://api.bilibili.com/x/web-interface/search/type"
COMMENT_API = "https://api.bilibili.com/x/v2/reply/main"
REQUEST_TIMEOUT = 15


def get_video_info_from_api(bvid: str) -> Optional[Dict]:
    """
    Fetch complete video metadata via Bilibili View API.

    Args:
        bvid: Bilibili video BV number (e.g., 'BV1GJ411x7h7').

    Returns:
        Dictionary with full video metadata, or None on failure.
        Fields: title, aid, bvid, author, author_uid, view, danmaku,
                reply, favorite, coin, share, like, pubdate, desc, pic, duration,
                source, timestamp
    """
    try:
        resp = requests.get(
            VIEW_API,
            params={"bvid": bvid},
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()

        if data.get("code") != 0:
            print(f"[API ERROR] View API returned code {data.get('code')}: {data.get('message')}")
            return None

        video_data = data["data"]
        stat = video_data.get("stat", {})
        author_info = video_data.get("owner", {})

        result = {
            "title": video_data.get("title", ""),
            "aid": video_data.get("aid", ""),
            "bvid": video_data.get("bvid", bvid),
            "author": author_info.get("name", ""),
            "author_uid": author_info.get("mid", ""),
            "author_face": author_info.get("face", ""),
            "view": stat.get("view", 0),
            "danmaku": stat.get("danmaku", 0),
            "reply": stat.get("reply", 0),
            "favorite": stat.get("favorite", 0),
            "coin": stat.get("coin", 0),
            "share": stat.get("share", 0),
            "like": stat.get("like", 0),
            "pubdate": video_data.get("pubdate", 0),
            "desc": video_data.get("desc", ""),
            "pic": video_data.get("pic", ""),
            "duration": video_data.get("duration", 0),
            "source": "api",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        return result

    except requests.exceptions.Timeout:
        print(f"[API TIMEOUT] View API request timed out for BV: {bvid}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"[API ERROR] Request failed: {e}")
        return None
    except Exception as e:
        print(f"[API ERROR] Unexpected error: {e}")
        return None


def search_videos(
    keyword: str,
    page: int = 1,
    page_size: int = 20,
) -> Optional[List[Dict]]:
    """
    Search Bilibili videos by keyword via open API.

    Args:
        keyword: Search keyword.
        page: Page number (1-based).
        page_size: Results per page.

    Returns:
        List of video info dicts, or None on failure.
    """
    try:
        resp = requests.get(
            SEARCH_API,
            params={
                "search_type": "video",
                "keyword": keyword,
                "page": page,
                "page_size": page_size,
            },
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()

        if data.get("code") != 0:
            print(f"[API ERROR] Search API returned code {data.get('code')}: {data.get('message')}")
            return None

        results = []
        for item in data["data"].get("result", []):
            # Clean HTML highlight tags from title
            import re
            title = re.sub(r"<em class=['\"']keyword['\"']>|</em>", "", item.get("title", ""))
            results.append({
                "bvid": item.get("bvid", ""),
                "aid": item.get("aid", ""),
                "title": title,
                "author": item.get("author", ""),
                "play": item.get("play", 0),
                "duration": item.get("duration", ""),
                "pubdate": item.get("pubdate", 0),
                "description": item.get("description", ""),
                "source": "api_search",
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            })

        return results

    except requests.exceptions.Timeout:
        print(f"[API TIMEOUT] Search API timed out for keyword: {keyword}")
        return None
    except Exception as e:
        print(f"[API ERROR] Search failed: {e}")
        return None


def get_comments(
    bvid: str,
    aid: int = None,
    page: int = 1,
    page_size: int = 20,
    sort: int = 1,  # 0=time, 1=hot
) -> Optional[List[Dict]]:
    """
    Fetch video comments via Bilibili Comment API.

    Args:
        bvid: Video BV number.
        aid: Video AV number. If None, use extract_aid_from_bvid() to convert.
        page: Page number.
        page_size: Comments per page.
        sort: Sort order (0=by time, 1=by hot).

    Returns:
        List of comment dicts, or None on failure.
    """
    # Convert BV to aid if needed
    if not aid:
        aid = extract_aid_from_bvid(bvid)
        if not aid:
            print("[API ERROR] Could not convert BV to aid for comments")
            return None

    try:
        resp = requests.get(
            COMMENT_API,
            params={
                "oid": aid,
                "type": 1,  # 1=video
                "pn": page,
                "ps": page_size,
                "sort": sort,
            },
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()

        if data.get("code") != 0:
            print(f"[API ERROR] Comment API returned code {data.get('code')}: {data.get('message')}")
            return None

        comments = []
        for reply in data["data"].get("replies", []):
            member = reply.get("member", {})
            comments.append({
                "rpid": reply.get("rpid", ""),
                "user": member.get("uname", ""),
                "user_uid": member.get("mid", ""),
                "content": reply.get("content", {}).get("message", ""),
                "like": reply.get("like", 0),
                "ctime": reply.get("ctime", 0),
                "source": "api_comment",
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            })

        return comments

    except requests.exceptions.Timeout:
        print(f"[API TIMEOUT] Comment API timed out for aid: {aid}")
        return None
    except Exception as e:
        print(f"[API ERROR] Comment fetch failed: {e}")
        return None


def extract_aid_from_bvid(bvid: str) -> Optional[int]:
    """
    Convert BV number to AV number via View API.

    Args:
        bvid: Bilibili video BV number.

    Returns:
        AV number (int), or None on failure.
    """
    try:
        resp = requests.get(
            VIEW_API,
            params={"bvid": bvid},
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()
        if data.get("code") == 0:
            return data["data"].get("aid")
        return None
    except Exception as e:
        print(f"[API ERROR] BV-to-aid conversion failed: {e}")
        return None


if __name__ == "__main__":
    # Quick test
    bvid = "BV1GJ411x7h7"
    print(f"[TEST] Fetching info for {bvid}...")
    info = get_video_info_from_api(bvid)
    if info:
        print(f"  Title: {info['title']}")
        print(f"  Author: {info['author']}")
        print(f"  Views: {info['view']}")
        print(f"  Likes: {info['like']}")
        print(f"  Source: {info['source']}")

    print("\n[TEST] Searching 'Python 爬虫'...")
    results = search_videos("Python 爬虫", page=1, page_size=3)
    if results:
        for r in results:
            print(f"  {r['author']}: {r['title'][:40]}... ({r['play']} plays)")

    print("\n[TEST] Fetching comments...")
    aid = extract_aid_from_bvid(bvid)
    comments = get_comments(bvid, aid=aid, page=1, page_size=3)
    if comments:
        for c in comments:
            print(f"  {c['user']}: {c['content'][:50]} ({c['like']} likes)")
