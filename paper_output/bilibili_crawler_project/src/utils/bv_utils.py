# -*- coding: utf-8 -*-
"""
BV Utility Module
=================
BV number extraction and conversion utilities.

Author: 颜旭东
"""

import re
from typing import Optional


def extract_bvid(text: str) -> Optional[str]:
    """
    Extract BV number from any text containing a Bilibili video URL or BV string.

    Args:
        text: URL or text containing a BV number.

    Returns:
        BV number string (e.g., 'BV1GJ411x7h7'), or None if not found.

    Examples:
        >>> extract_bvid("https://www.bilibili.com/video/BV1GJ411x7h7")
        'BV1GJ411x7h7'
        >>> extract_bvid("BV1xx411c7mD")
        'BV1xx411c7mD'
    """
    pattern = r'(BV[a-zA-Z0-9]{10})'
    match = re.search(pattern, text)
    return match.group(1) if match else None


def is_valid_bvid(bvid: str) -> bool:
    """
    Validate whether a string is a valid BV number.

    Args:
        bvid: String to validate.

    Returns:
        True if the string matches BV number format.
    """
    if not bvid:
        return False
    return bool(re.fullmatch(r'BV[a-zA-Z0-9]{10}', bvid))


if __name__ == "__main__":
    test_urls = [
        "https://www.bilibili.com/video/BV1GJ411x7h7",
        "https://www.bilibili.com/BV1xx411c7mD?spm_id_from=333.337.0.0",
        "BV1GJ411x7h7",
        "not a bv number",
    ]
    for url in test_urls:
        bvid = extract_bvid(url)
        valid = is_valid_bvid(bvid) if bvid else False
        print(f"Input: {url:60s} -> BV: {str(bvid):15s} Valid: {valid}")
