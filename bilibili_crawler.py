from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException, InvalidSessionIdException
import os
import time
import json
import re
import tempfile
import shutil
import random
import requests

# ============================================================
# 数据分析 & 图表（新增）
# ============================================================
import matplotlib
matplotlib.use("Agg")                          # 无 GUI 后端，适合服务器 / 无头环境
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from collections import Counter

# 中文字体 —— Windows 用 SimHei，macOS 用 PingFang / Heiti，Linux 用 WenQuanYi
plt.rcParams["font.sans-serif"] = ["SimHei", "PingFang SC", "Heiti SC", "WenQuanYi Micro Hei"]
plt.rcParams["axes.unicode_minus"] = False    # 负号正常显示


# ---------- 图表生成工具 ----------

def save_figure(fig, name):
    """保存图表到当前目录的 charts/ 子文件夹，自动创建目录。"""
    os.makedirs("charts", exist_ok=True)
    path = os.path.join("charts", name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    print(f"📊 图表已保存：{path}")
    return path


def plot_video_stats(info_dict, title_extra=""):
    """
    单视频统计雷达图 + 柱状图。
    info_dict: get_video_info_from_api 返回的字典。
    """
    keys = ["view", "like", "coin", "favorite", "share", "reply", "danmaku"]
    labels = ["播放", "点赞", "硬币", "收藏", "分享", "评论", "弹幕"]
    values = [info_dict.get(k, 0) or 0 for k in keys]

    # 跳过全零
    if all(v == 0 for v in values):
        print("⚠️ 所有统计值为 0，跳过图表。")
        return

    title = info_dict.get("title", "未知视频")
    bvid = info_dict.get("bvid", "")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))
    fig.suptitle(f"{title}{title_extra}\nBV号：{bvid}", fontsize=13, fontweight="bold")

    # --- 左：柱状图 ---
    colors = ["#00a1d6", "#fb7299", "#f4ba3b", "#6dc781", "#ff6b6b", "#9b59b6", "#e67e22"]
    bars = ax1.bar(labels, values, color=colors, edgecolor="white", linewidth=0.8)
    ax1.set_title("📈 数据概览（柱状图）", fontsize=12)
    ax1.set_ylabel("数量")
    # 柱顶显示数值
    for bar, v in zip(bars, values):
        if v > 0:
            ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max(values) * 0.02,
                     f"{v:,}", ha="center", va="bottom", fontsize=8, color="#333")
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1e4:.0f}万" if x >= 1e4 else f"{x:.0f}"))

    # --- 右：环形图（donut）---
    explode = [0.02] * len(labels)
    wedges, texts, autotexts = ax2.pie(
        values, labels=labels, autopct="%1.1f%%", startangle=140,
        colors=colors, explode=explode, pctdistance=0.78,
        textprops={"fontsize": 9},
    )
    ax2.set_title("📊 占比分布（环形图）", fontsize=12)
    # 中心挖空 → 环形
    centre_circle = plt.Circle((0, 0), 0.60, fc="white", linewidth=0)
    ax2.add_artist(centre_circle)
    ax2.text(0, 0, f"总互动\n{sum(values):,}", ha="center", va="center", fontsize=10, fontweight="bold")

    save_figure(fig, f"single_{bvid}.png")
    plt.close(fig)


def plot_multi_video_compare(videos):
    """
    多视频横向柱状图对比。
    videos: list[dict] —— 每个 dict 至少含 title/bvid/view/like/coin/favorite
    """
    if len(videos) < 2:
        print("⚠️ 至少需要 2 个视频才能对比。")
        return

    titles = [v.get("title", "?")[:12] for v in videos]
    x = range(len(titles))

    metrics = [
        ("view", "播放", "#00a1d6"),
        ("like", "点赞", "#fb7299"),
        ("coin", "硬币", "#f4ba3b"),
        ("favorite", "收藏", "#6dc781"),
        ("share", "分享", "#ff6b6b"),
    ]

    fig, axes = plt.subplots(len(metrics), 1, figsize=(10, 3 * len(metrics)))
    fig.suptitle("📊 多视频数据对比", fontsize=14, fontweight="bold")

    for idx, (key, label, color) in enumerate(metrics):
        ax = axes[idx] if len(metrics) > 1 else axes
        vals = [v.get(key, 0) or 0 for v in videos]
        bars = ax.barh(titles, vals, color=color, edgecolor="white")
        ax.set_title(label, fontsize=11)
        ax.invert_yaxis()
        for bar, v in zip(bars, vals):
            if v > 0:
                ax.text(bar.get_width() + max(vals) * 0.01, bar.get_y() + bar.get_height() / 2,
                        f"{v:,}", va="center", fontsize=8, color="#333")

    plt.tight_layout()
    save_figure(fig, "multi_compare.png")
    plt.close(fig)


def plot_search_analysis(search_results, keyword=""):
    """
    搜索词分析：Top10 播放量条形图、时长分布饼图、UP主作品数 Top5。
    search_results: search_videos 返回的列表。
    """
    if not search_results:
        print("⚠️ 无搜索结果，跳过图表。")
        return

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    fig.suptitle(f"🔍 搜索分析：\"{keyword}\"（共 {len(search_results)} 条结果）", fontsize=13, fontweight="bold")

    # --- 1. Top10 播放量 ---
    top10 = sorted(search_results, key=lambda x: x.get("view", 0) or 0, reverse=True)[:10]
    names = [v.get("title", "?")[:10] for v in top10]
    views = [v.get("view", 0) or 0 for v in top10]
    colors1 = plt.cm.Blues([0.3 + 0.7 * i / len(names) for i in range(len(names))])
    axes[0].barh(names, views, color=colors1, edgecolor="white")
    axes[0].set_title("🏆 Top10 播放量")
    axes[0].invert_yaxis()
    axes[0].xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1e4:.0f}万" if x >= 1e4 else f"{x:.0f}"))
    for i, (n, v) in enumerate(zip(names, views)):
        if v > 0:
            axes[0].text(v + max(views) * 0.01, i, f"{v:,}", va="center", fontsize=7, color="#333")

    # --- 2. 时长分布（饼图）---
    duration_bins = {"<2分钟": 0, "2-10分钟": 0, "10-30分钟": 0, "30-60分钟": 0, ">1小时": 0}
    for v in search_results:
        dur_str = v.get("duration", "0:00")
        try:
            parts = dur_str.split(":")
            total_sec = int(parts[0]) * 60 + int(parts[1]) if len(parts) == 2 else int(parts[0])
        except Exception:
            total_sec = 0
        if total_sec < 120:
            duration_bins["<2分钟"] += 1
        elif total_sec < 600:
            duration_bins["2-10分钟"] += 1
        elif total_sec < 1800:
            duration_bins["10-30分钟"] += 1
        elif total_sec <= 3600:
            duration_bins["30-60分钟"] += 1
        else:
            duration_bins[">1小时"] += 1

    pie_labels = [k for k, v in duration_bins.items() if v > 0]
    pie_vals = [v for v in duration_bins.values() if v > 0]
    pie_colors = ["#a5d6ff", "#4fc3f7", "#29b6f6", "#0288d1", "#01579b"]
    axes[1].pie(pie_vals, labels=pie_labels, autopct="%1.1f%%", startangle=140,
                colors=pie_colors[:len(pie_labels)])
    axes[1].set_title("⏱ 视频时长分布")

    # --- 3. UP主上榜数 Top5 ---
    up_counter = Counter(v.get("uploader", "未知") for v in search_results)
    top_ups = up_counter.most_common(5)
    up_names = [u[0][:10] for u in top_ups]
    up_counts = [u[1] for u in top_ups]
    colors3 = plt.cm.Oranges([0.3 + 0.7 * i / len(up_names) for i in range(len(up_names))])
    axes[2].bar(up_names, up_counts, color=colors3, edgecolor="white")
    axes[2].set_title("👤 UP主作品数 Top5")
    axes[2].set_ylabel("视频数")
    for bar, c in zip(axes[2].patches, up_counts):
        axes[2].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                     str(c), ha="center", fontsize=10, fontweight="bold")

    plt.tight_layout()
    save_figure(fig, f"search_{keyword or 'unknown'}.png")
    plt.close(fig)


def plot_comment_analysis(comments, bvid=""):
    """
    评论分析：评论长度直方图、情感极性（简单实现）、高频词云（可选）。
    comments: get_comments 返回的列表。
    """
    if not comments:
        print("⚠️ 无评论数据，跳过图表。")
        return

    # 长度分布
    lengths = [len(c.get("content", "")) for c in comments]
    # 点赞分布
    likes = [c.get("like", 0) or 0 for c in comments]

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle(f"💬 评论分析  BV号：{bvid}（共 {len(comments)} 条）", fontsize=13, fontweight="bold")

    # 左：评论长度直方图
    axes[0].hist(lengths, bins=15, color="#fb7299", edgecolor="white", alpha=0.85)
    axes[0].axvline(sum(lengths) / max(len(lengths), 1), color="red", linestyle="--", label=f"均值 {sum(lengths)//max(len(lengths),1)}字")
    axes[0].set_title("📝 评论长度分布")
    axes[0].set_xlabel("字数")
    axes[0].set_ylabel("评论数")
    axes[0].legend(fontsize=9)

    # 右：点赞数 Top10 评论
    top_likes = sorted(zip(likes, comments), key=lambda x: x[0], reverse=True)[:10]
    top_names = [c[1].get("user", "?")[:8] for c in top_likes]
    top_vals = [c[0] for c in top_likes]
    axes[1].barh(top_names, top_vals, color="#00a1d6", edgecolor="white")
    axes[1].set_title("👍 点赞 Top10 评论")
    axes[1].invert_yaxis()
    for i, v in enumerate(top_vals):
        axes[1].text(v + max(top_vals) * 0.02, i, str(v), va="center", fontsize=8, color="#333")

    plt.tight_layout()
    save_figure(fig, f"comments_{bvid}.png")
    plt.close(fig)


def analyze_and_chart(info_or_list, keyword_or_bvid="", chart_type="auto"):
    """
    统一的入口：自动判断数据类型并生成对应图表。

    参数:
        info_or_list: dict（单视频） 或 list[dict]（搜索/多视频）
        keyword_or_bvid: 搜索词或 BV 号，用于标题
        chart_type: "auto" / "single" / "compare" / "search" / "comment"
    """
    if isinstance(info_or_list, dict):
        plot_video_stats(info_or_list)
    elif isinstance(info_or_list, list) and info_or_list:
        # 判断是搜索结果还是多视频对比
        if "duration" in info_or_list[0]:
            plot_search_analysis(info_or_list, keyword_or_bvid)
        else:
            plot_multi_video_compare(info_or_list)
    else:
        print("⚠️ 无法识别数据类型，跳过图表生成。")


# ============================================================
# 原有功能（保持不变）
# ============================================================

def create_driver(user_data_dir=None, headless=False):
    """创建 Edge 浏览器实例，并注入反检测脚本。"""
    opt = webdriver.EdgeOptions()

    if user_data_dir:
        opt.add_argument(f"user-data-dir={user_data_dir}")
        opt.add_argument("profile-directory=Default")

    opt.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/149.0.0.0 Safari/537.36 Edg/149.0.0.0"
    )
    opt.add_experimental_option("excludeSwitches", ["enable-automation"])
    opt.add_experimental_option("useAutomationExtension", False)
    opt.add_argument("--disable-blink-features=AutomationControlled")

    opt.add_argument("--disable-gpu")
    opt.add_argument("--no-sandbox")
    opt.add_argument("--disable-dev-shm-usage")
    opt.add_argument("--remote-allow-origins=*")
    opt.add_argument("--no-first-run")
    opt.add_argument("--no-default-browser-check")

    if headless:
        opt.add_argument("--headless")

    service = Service(EdgeChromiumDriverManager().install())
    driver = webdriver.Edge(service=service, options=opt)

    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": """
        Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
        Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
        Object.defineProperty(navigator, 'languages', {get: () => ['zh-CN', 'zh', 'en']});
        window.chrome = { runtime: {} };
        """
    })
    return driver


def is_driver_alive(driver):
    try:
        driver.execute_script("return navigator.webdriver")
        return True
    except Exception:
        return False


def random_sleep(a=0.5, b=2.0):
    time.sleep(random.uniform(a, b))


def human_like_scroll(driver):
    try:
        total_height = driver.execute_script("return document.body.scrollHeight")
        for y in range(0, total_height, random.randint(300, 600)):
            driver.execute_script(f"window.scrollTo(0, {y});")
            random_sleep(0.2, 0.6)
        driver.execute_script("window.scrollTo(0, 0);")
    except Exception:
        pass


def safe_quit(driver):
    try:
        if is_driver_alive(driver):
            driver.quit()
    except Exception:
        pass


def wait_for_login(driver, site_name="B站"):
    print(f"\n>>> 浏览器已打开，请手动登录{site_name}（仅第一次需要登录）")
    print(">>> 登录完成后，不要关闭浏览器窗口，直接在本终端按 Enter 继续...")
    try:
        input(">>> 登录完毕按 Enter：")
    except EOFError:
        pass

    if not is_driver_alive(driver):
        print("\n!!! 检测到浏览器窗口已被关闭或连接断开。")
        return False
    return True


def extract_bvid(url):
    """从 B站视频链接提取 BV 号。"""
    match = re.search(r"BV[0-9a-zA-Z]+", url)
    return match.group(0) if match else None


def extract_aid_from_bvid(bvid):
    """通过 B站 API 将 BV 号转为 aid。"""
    try:
        resp = requests.get(
            f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}",
            headers={"User-Agent": "Mozilla/5.0", "Referer": "https://www.bilibili.com"},
            timeout=10,
        )
        data = resp.json()
        if data.get("data"):
            return data["data"].get("aid")
    except Exception as e:
        print(f"BV 转 aid 失败：{e}")
    return None


def get_video_info_from_api(bvid):
    """通过 B站公开 API 获取视频信息（最稳定）。"""
    try:
        resp = requests.get(
            f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}",
            headers={"User-Agent": "Mozilla/5.0", "Referer": "https://www.bilibili.com"},
            timeout=10,
        )
        data = resp.json()
        if data.get("code") != 0 or not data.get("data"):
            return None

        d = data["data"]
        owner = d.get("owner", {})
        stat = d.get("stat", {})

        return {
            "bvid": bvid,
            "aid": d.get("aid"),
            "title": d.get("title"),
            "description": d.get("desc"),
            "url": f"https://www.bilibili.com/video/{bvid}",
            "uploader": owner.get("name"),
            "uploader_mid": owner.get("mid"),
            "view": stat.get("view"),
            "like": stat.get("like"),
            "coin": stat.get("coin"),
            "favorite": stat.get("favorite"),
            "share": stat.get("share"),
            "reply": stat.get("reply"),
            "danmaku": stat.get("danmaku"),
            "duration": d.get("duration"),
            "pubdate": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(d.get("pubdate", 0))),
            "source": "api",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
    except Exception as e:
        print(f"API 获取视频信息失败：{e}")
    return None


def get_video_info_from_page(driver, url):
    """从 B站视频页 DOM 提取信息（备用）。"""
    driver.get(url)
    WebDriverWait(driver, 15).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )
    random_sleep(1, 2)
    human_like_scroll(driver)
    random_sleep(0.5, 1)

    title = None
    selectors_title = [
        "//h1[@class='video-title']",
        "//h1[contains(@class,'video-title')]",
        "//span[@class='tit']",
        "//h1",
    ]
    for xpath in selectors_title:
        try:
            elem = driver.find_element(By.XPATH, xpath)
            text = elem.text.strip()
            if text:
                title = text
                break
        except NoSuchElementException:
            continue

    uploader = None
    selectors_up = [
        "//a[contains(@class,'up-name')]",
        "//a[@class='username']",
        "//div[contains(@class,'up-info')]//a",
    ]
    for xpath in selectors_up:
        try:
            elem = driver.find_element(By.XPATH, xpath)
            text = elem.text.strip()
            if text:
                uploader = text
                break
        except NoSuchElementException:
            continue

    return {
        "url": url,
        "bvid": extract_bvid(url),
        "title": title,
        "uploader": uploader,
        "source": "page",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    }


def search_videos(keyword, page=1, page_size=20):
    """通过 B站搜索 API 搜索视频。"""
    try:
        url = "https://api.bilibili.com/x/web-interface/search/type"
        params = {
            "keyword": keyword,
            "search_type": "video",
            "page": page,
            "page_size": page_size,
        }
        headers = {
            "User-Agent": "Mozilla/5.0",
            "Referer": f"https://search.bilibili.com/all?keyword={keyword}",
        }
        resp = requests.get(url, params=params, headers=headers, timeout=10)
        data = resp.json()

        if data.get("code") != 0 or not data.get("data"):
            return []

        results = []
        for item in data["data"].get("result", []):
            results.append({
                "bvid": item.get("bvid"),
                "title": item.get("title").replace("<em class=\"keyword\">", "").replace("</em>", ""),
                "url": f"https://www.bilibili.com/video/{item.get('bvid')}",
                "uploader": item.get("author"),
                "view": item.get("play"),
                "duration": item.get("duration"),
                "pubdate": item.get("pubdate"),
            })
        return results
    except Exception as e:
        print(f"搜索失败：{e}")
        return []


def get_comments(bvid, page=1, page_size=20):
    """获取视频评论（需要 aid）。"""
    aid = extract_aid_from_bvid(bvid)
    if not aid:
        return []

    try:
        url = "https://api.bilibili.com/x/v2/reply"
        params = {"type": 1, "oid": aid, "pn": page, "ps": page_size}
        headers = {"User-Agent": "Mozilla/5.0", "Referer": f"https://www.bilibili.com/video/{bvid}"}
        resp = requests.get(url, params=params, headers=headers, timeout=10)
        data = resp.json()

        if data.get("code") != 0 or not data.get("data"):
            return []

        comments = []
        for reply in data["data"].get("replies", []):
            member = reply.get("member", {})
            comments.append({
                "user": member.get("uname"),
                "content": reply.get("content", {}).get("message"),
                "like": reply.get("like"),
                "ctime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(reply.get("ctime", 0))),
            })
        return comments
    except Exception as e:
        print(f"获取评论失败：{e}")
        return []


def crawl_bilibili_video(url, user_data_dir=None, headless=False, auto_login=False, do_chart=True):
    """抓取单个 B站视频信息，可选生成图表。"""
    bvid = extract_bvid(url)
    if not bvid:
        print("无法从 URL 中识别 BV 号")
        return None

    print(f"识别到 BV 号：{bvid}")

    info = get_video_info_from_api(bvid)
    if info:
        print("\n===== 视频信息（来自 API）=====")
        print(json.dumps(info, ensure_ascii=False, indent=2))
        with open("bilibili_result.json", "w", encoding="utf-8") as f:
            json.dump(info, f, ensure_ascii=False, indent=2)
        print("结果已保存到 bilibili_result.json")

        if do_chart:
            plot_video_stats(info)

        return info

    print("API 获取失败，尝试用 Selenium 解析页面...")

    if user_data_dir is None:
        user_data_dir = os.path.join(os.getcwd(), "edge_user_data_bili")

    driver = None
    try:
        driver = create_driver(user_data_dir, headless=headless)

        if auto_login:
            driver.get("https://www.bilibili.com")
            if not wait_for_login(driver, site_name="B站"):
                safe_quit(driver)
                return None

        info = get_video_info_from_page(driver, url)
        print("\n===== 视频信息（来自页面）=====")
        print(json.dumps(info, ensure_ascii=False, indent=2))
        with open("bilibili_result.json", "w", encoding="utf-8") as f:
            json.dump(info, f, ensure_ascii=False, indent=2)
        print("结果已保存到 bilibili_result.json")

        if do_chart:
            plot_video_stats(info)

        return info

    except Exception as e:
        print("抓取失败：", e)
        return None
    finally:
        safe_quit(driver)


# ============================================================
# 高级分析：综合报告
# ============================================================

def generate_insight_report(info):
    """打印一份可读的数据洞察报告。"""
    if not info:
        return

    view = info.get("view") or 0
    like = info.get("like") or 0
    coin = info.get("coin") or 0
    fav = info.get("favorite") or 0
    share = info.get("share") or 0
    reply = info.get("reply") or 0
    dm = info.get("danmaku") or 0

    print("\n" + "=" * 50)
    print(f"📊 数据洞察报告：{info.get('title', '?')}")
    print("=" * 50)
    print(f"UP 主：{info.get('uploader', '?')}")
    print(f"发布时间：{info.get('pubdate', '?')}")
    print(f"时长：{info.get('duration', 0)} 秒")
    print()

    # 播放 → 点赞转化
    if view > 0:
        lr = like / view * 100
        print(f"💡 点赞率：{lr:.2f}%（每 100 播放约有 {like / view * 100:.1f} 人点赞）")
    if like > 0:
        cr = coin / like * 100 if coin else 0
        print(f"💡 投币/点赞比：{cr:.2f}%（投币数 / 点赞数）")
    if fav > 0 and like > 0:
        fr = fav / like * 100
        print(f"💡 收藏/点赞比：{fr:.2f}%（收藏数 / 点赞数）")
    if view > 0:
        er = dm / view * 100 if dm else 0
        print(f"💡 弹幕密度：{er:.2f}%（弹幕数 / 播放数）")
        sr = (like + coin + fav + dm) / view * 100
        print(f"💡 互动率：{sr:.2f}%（总互动 / 播放数）")

    # 质量评级
    print("\n📌 综合评级：", end=" ")
    if like / max(view, 1) > 0.05:
        print("⭐ 高赞视频（点赞率 >5%）")
    elif like / max(view, 1) > 0.02:
        print("👍 中等热度（点赞率 >2%）")
    else:
        print("📺 普通视频")

    print("=" * 50 + "\n")


def main():
    # ========= 示例 1：单视频 + 图表 + 洞察报告 =========
    video_url = "https://www.bilibili.com/video/BV1GJ411x7h7"
    info = crawl_bilibili_video(video_url, headless=False, auto_login=False, do_chart=True)
    if info:
        generate_insight_report(info)

    # ========= 示例 2：搜索 + 图表 =========
    keyword = "Python 教程"
    results = search_videos(keyword, page=1, page_size=20)
    print(f"\n搜索「{keyword}」得到 {len(results)} 条结果")
    if results:
        plot_search_analysis(results, keyword)

    # ========= 示例 3：评论 + 图表 =========
    comments = get_comments("BV1GJ411x7h7", page=1, page_size=20)
    print(f"\n获取到 {len(comments)} 条评论")
    if comments:
        plot_comment_analysis(comments, "BV1GJ411x7h7")

    # ========= 示例 4：多视频对比 =========
    # 手动构建对比数据（也可从搜索结果中提取）
    compare_videos = [
        crawl_bilibili_video("https://www.bilibili.com/video/BV1GJ411x7h7", do_chart=False),
        crawl_bilibili_video("https://www.bilibili.com/video/BV1sJ4m1u77C", do_chart=False),
    ]
    compare_videos = [v for v in compare_videos if v]
    if len(compare_videos) >= 2:
        plot_multi_video_compare(compare_videos)


if __name__ == "__main__":
    main()
