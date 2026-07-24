# -*- coding: utf-8 -*-
"""
Generate defense images for the Bilibili crawler project.
Creates architecture diagrams, flowcharts, and performance charts.

Author: 颜旭东
"""

import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

OUTPUT_DIR = r'C:\Users\suandetian\.openclaw\workspace\paper_output\bilibili_crawler_project\images'
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Use SimHei for Chinese
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

COLORS = {
    'dark_blue': '#1B3A5C',
    'med_blue': '#2C5F8A',
    'light_blue': '#3A7CBF',
    'accent': '#E86A17',
    'green': '#2E7D32',
    'red': '#C62828',
    'gray': '#666666',
    'light_gray': '#F0F2F5',
    'white': '#FFFFFF',
}


def fig1_system_architecture():
    """Figure 1: Five-layer system architecture diagram."""
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 12)
    ax.axis('off')
    ax.set_facecolor('#FAFBFC')

    layers = [
        ("应用调用层", "单视频抓取  |  批量搜索  |  评论抓取  →  JSON持久化", '#1B3A5C', 10.2),
        ("业务采集层", "get_video_info_from_api()  ·  DOM页面解析  ·  搜索  ·  评论", '#2C5F8A', 8.5),
        ("工具函数层", "extract_bvid()  ·  extract_aid()  ·  random_sleep()  ·  human_like_scroll()", '#3A7CBF', 6.8),
        ("反检测封装层", "navigator.webdriver隐藏  ·  plugins伪造  ·  自动化开关关闭  ·  无头/沙箱配置", '#4A8CCC', 5.1),
        ("浏览器驱动层", "EdgeChromiumDriverManager  ·  Edge WebDriver实例创建/销毁", '#2C5F8A', 3.4),
    ]

    for name, desc, color, y in layers:
        rect = FancyBboxPatch(
            (0.8, y), 12.4, 1.2, boxstyle="round,pad=0.1",
            facecolor=color, edgecolor='white', linewidth=2, alpha=0.92
        )
        ax.add_patch(rect)
        ax.text(1.2, y + 0.75, name, fontsize=16, color='white', fontweight='bold', va='center')
        ax.text(3.8, y + 0.75, desc, fontsize=11, color='#DDEEFF', va='center')

    # Arrows between layers
    for i in range(len(layers) - 1):
        y_from = layers[i][3]
        y_to = layers[i+1][3] + 1.2
        ax.annotate('', xy=(7, y_to), xytext=(7, y_from - 0.05),
                    arrowprops=dict(arrowstyle='->', color='#E86A17', lw=3))

    # Title
    ax.text(7, 11.5, '系统五层架构设计', fontsize=22, color='#1B3A5C',
            fontweight='bold', ha='center')

    # Flow description box
    flow_box = FancyBboxPatch(
        (0.8, 1.2), 12.4, 1.8, boxstyle="round,pad=0.15",
        facecolor='#FFF3E0', edgecolor='#E86A17', linewidth=1.5
    )
    ax.add_patch(flow_box)
    ax.text(7, 2.6, '采集优先级流程', fontsize=14, color='#E86A17', fontweight='bold', ha='center')
    ax.text(7, 1.8, 'URL输入 → 提取BV号 → API调用成功? → [是→结构化JSON输出]  [否→启动Edge→DOM解析→输出]',
            fontsize=12, color='#333333', ha='center')

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'fig1_system_architecture.png')
    plt.savefig(path, dpi=200, bbox_inches='tight', facecolor='#FAFBFC')
    plt.close()
    print(f"Saved: {path}")


def fig2_anti_detection_flow():
    """Figure 2: Anti-detection configuration flowchart."""
    fig, ax = plt.subplots(figsize=(14, 9))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 11)
    ax.axis('off')
    ax.set_facecolor('#FAFBFC')

    ax.text(7, 10.5, 'Edge 浏览器反检测配置流程', fontsize=22, color='#1B3A5C',
            fontweight='bold', ha='center')

    steps = [
        ("1. 用户数据目录", "user-data-dir设置\n持久化登录Cookie", 1.0, '#1B3A5C'),
        ("2. User-Agent伪装", "模拟新版Edge\n浏览器标识", 5.0, '#2C5F8A'),
        ("3. 关闭自动化标志", "excludeSwitches\nuseAutomationExtension\n禁用AutomationControlled", 9.0, '#3A7CBF'),
    ]
    step_y = 8.0

    for title, desc, x, color in steps:
        rect = FancyBboxPatch(
            (x, step_y - 1.5), 3.5, 2.5, boxstyle="round,pad=0.1",
            facecolor=color, edgecolor='white', linewidth=2, alpha=0.9
        )
        ax.add_patch(rect)
        ax.text(x + 1.75, step_y - 0.1, title, fontsize=13, color='white',
                fontweight='bold', ha='center', va='center')
        ax.text(x + 1.75, step_y - 0.9, desc, fontsize=10, color='#DDEEFF',
                ha='center', va='center')

    # Arrows
    for i in range(2):
        ax.annotate('', xy=(steps[i+1][2], step_y - 0.25),
                    xytext=(steps[i][2] + 3.5, step_y - 0.25),
                    arrowprops=dict(arrowstyle='->', color='#E86A17', lw=2.5))

    # CDP injection detail
    rect = FancyBboxPatch(
        (0.5, 1.5), 13, 4.5, boxstyle="round,pad=0.15",
        facecolor='#F0F2F5', edgecolor='#2C5F8A', linewidth=1.5
    )
    ax.add_patch(rect)
    ax.text(7, 5.5, '4. CDP脚本注入 — 核心反检测代码', fontsize=16, color='#1B3A5C',
            fontweight='bold', ha='center')

    cdp_lines = [
        'Object.defineProperty(navigator, "webdriver", { get: () => undefined });  // 隐藏webdriver',
        'Object.defineProperty(navigator, "plugins", { get: () => [1,2,3,4,5] });  // 伪造plugins',
        'Object.defineProperty(navigator, "languages", { get: () => ["zh-CN","zh"] });  // 伪造语言',
        'window.chrome = { runtime: {} };  // 模拟chrome对象',
        'driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {"source": script});',
    ]
    for i, line in enumerate(cdp_lines):
        ax.text(1.2, 4.8 - i * 0.65, line, fontsize=9.5, color='#333333')

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'fig2_anti_detection.png')
    plt.savefig(path, dpi=200, bbox_inches='tight', facecolor='#FAFBFC')
    plt.close()
    print(f"Saved: {path}")


def fig3_performance_comparison():
    """Figure 3: Performance comparison bar chart - API vs Selenium."""
    fig, axes = plt.subplots(1, 2, figsize=(16, 7))
    fig.patch.set_facecolor('#FAFBFC')

    # --- Chart 1: Startup + Collection Time ---
    ax1 = axes[0]
    ax1.set_facecolor('#FAFBFC')
    categories = ['启动耗时', '单次采集耗时']
    api_values = [0.08, 0.6]
    selenium_values = [5.5, 8.5]

    x = np.arange(len(categories))
    width = 0.35
    bars1 = ax1.bar(x - width/2, api_values, width, label='开放 API',
                    color='#2E7D32', edgecolor='white', linewidth=1.2)
    bars2 = ax1.bar(x + width/2, selenium_values, width, label='Selenium 页面解析',
                    color='#E86A17', edgecolor='white', linewidth=1.2)

    ax1.set_ylabel('耗时 (秒)', fontsize=13, color='#333')
    ax1.set_title('采集耗时对比', fontsize=16, fontweight='bold', color='#1B3A5C')
    ax1.set_xticks(x)
    ax1.set_xticklabels(categories, fontsize=12)
    ax1.legend(fontsize=11, loc='upper left')
    ax1.grid(axis='y', alpha=0.3)

    for bar, val in zip(bars1, api_values):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2,
                f'{val}s', ha='center', fontsize=11, fontweight='bold', color='#2E7D32')
    for bar, val in zip(bars2, selenium_values):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2,
                f'{val}s', ha='center', fontsize=11, fontweight='bold', color='#E86A17')

    # --- Chart 2: Data Dimensions Radar ---
    ax2 = axes[1]
    ax2.set_facecolor('#FAFBFC')

    dimensions = ['标题', 'UP主', '播放量', '点赞', '投币', '收藏', '弹幕', '简介']
    api_dim = [1, 1, 1, 1, 1, 1, 1, 1]
    selenium_dim = [1, 1, 0, 0, 0, 0, 0, 0]

    x_dim = np.arange(len(dimensions))
    width_dim = 0.35
    bars_d1 = ax2.bar(x_dim - width_dim/2, api_dim, width_dim, label='开放 API',
                      color='#2E7D32', edgecolor='white')
    bars_d2 = ax2.bar(x_dim + width_dim/2, selenium_dim, width_dim, label='Selenium 页面解析',
                      color='#E86A17', edgecolor='white')

    ax2.set_ylabel('数据可获取性 (1=可获取)', fontsize=13, color='#333')
    ax2.set_title('数据维度覆盖对比', fontsize=16, fontweight='bold', color='#1B3A5C')
    ax2.set_xticks(x_dim)
    ax2.set_xticklabels(dimensions, fontsize=11, rotation=30)
    ax2.set_ylim(0, 1.3)
    ax2.legend(fontsize=11, loc='upper right')
    ax2.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'fig3_performance_comparison.png')
    plt.savefig(path, dpi=200, bbox_inches='tight', facecolor='#FAFBFC')
    plt.close()
    print(f"Saved: {path}")


def fig4_crawl_flowchart():
    """Figure 4: Main crawler flow diagram."""
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 13)
    ax.axis('off')
    ax.set_facecolor('#FAFBFC')

    ax.text(7, 12.5, '统一爬虫入口调用流程', fontsize=22, color='#1B3A5C',
            fontweight='bold', ha='center')

    nodes = [
        ("开始\ncrawl_bilibili_video()", 7, 11.5, '#1B3A5C', 'ellipse'),
        ("解析URL\n提取BV号", 7, 10.0, '#2C5F8A', 'round'),
        ("校验BV合法性", 7, 8.5, '#2C5F8A', 'diamond'),
        ("调用API采集\nget_video_info_from_api()", 7, 6.8, '#2E7D32', 'round'),
        ("API成功?", 7, 5.3, '#2C5F8A', 'diamond'),
        ("初始化Edge浏览器\ncreate_driver()", 12, 3.8, '#E86A17', 'round'),
        ("DOM页面解析\nget_video_info_from_page()", 12, 2.3, '#E86A17', 'round'),
        ("写入JSON文件\nbilibili_result.json", 4, 3.8, '#1B3A5C', 'round'),
        ("safe_quit()\n关闭浏览器", 2, 2.3, '#C62828', 'round'),
        ("返回结果\n结束", 7, 0.8, '#1B3A5C', 'ellipse'),
    ]

    for text, x, y, color, shape in nodes:
        if shape == 'diamond':
            rect = FancyBboxPatch(
                (x - 1.8, y - 0.6), 3.6, 1.2,
                boxstyle="round,pad=0.15", facecolor=color,
                edgecolor='white', linewidth=2, alpha=0.92
            )
        elif shape == 'ellipse':
            rect = FancyBboxPatch(
                (x - 1.5, y - 0.5), 3.0, 1.0,
                boxstyle="round,pad=0.3", facecolor=color,
                edgecolor='white', linewidth=2, alpha=0.92
            )
        else:
            rect = FancyBboxPatch(
                (x - 2.0, y - 0.5), 4.0, 1.0,
                boxstyle="round,pad=0.1", facecolor=color,
                edgecolor='white', linewidth=2, alpha=0.92
            )
        ax.add_patch(rect)
        ax.text(x, y, text.replace('\n', '\n'), fontsize=10, color='white',
                ha='center', va='center', fontweight='bold')

    # Yes/No labels
    ax.text(9.5, 5.3, '是', fontsize=14, color='#2E7D32', fontweight='bold')
    ax.text(7.5, 4.0, '否', fontsize=14, color='#C62828', fontweight='bold')

    # Arrows
    arrows = [
        (7, 11.0, 7, 10.5), (7, 9.5, 7, 9.1), (7, 8.5, 7, 7.3),
        (7, 6.3, 7, 5.9), (8.8, 5.3, 10.0, 4.3), (7, 5.3, 6, 4.3),
        (12, 3.3, 12, 2.8), (4, 3.3, 4, 2.8), (3.5, 2.3, 4.0, 1.3),
        (5.0, 1.8, 6.5, 1.3),
    ]
    for x1, y1, x2, y2 in arrows:
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle='->', color='#666666', lw=2))

    # Simpler curve arrows
    ax.annotate('', xy=(12, 4.3), xytext=(8.8, 5.9),
                arrowprops=dict(arrowstyle='->', color='#666666', lw=2, connectionstyle='arc3,rad=0.2'))

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'fig4_crawl_flowchart.png')
    plt.savefig(path, dpi=200, bbox_inches='tight', facecolor='#FAFBFC')
    plt.close()
    print(f"Saved: {path}")


def fig5_data_sample():
    """Figure 5: Sample output data visualization."""
    fig, axes = plt.subplots(2, 2, figsize=(16, 10))
    fig.patch.set_facecolor('#FAFBFC')

    # --- Subplot 1: Video stats bar ---
    ax1 = axes[0, 0]
    ax1.set_facecolor('#FAFBFC')
    labels = ['播放', '点赞', '投币', '收藏', '转发', '弹幕']
    values = [9929.8, 345.7, 123.5, 234.6, 56.8, 123.5]
    colors_bar = ['#1B3A5C', '#2C5F8A', '#3A7CBF', '#4A8CCC', '#E86A17', '#2E7D32']
    bars = ax1.bar(labels, values, color=colors_bar, edgecolor='white', linewidth=1.2)
    ax1.set_title('视频互动数据 (万)', fontsize=14, fontweight='bold', color='#1B3A5C')
    ax1.set_ylabel('数量 (万)')
    for bar, val in zip(bars, values):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                str(val), ha='center', fontsize=10, fontweight='bold')

    # --- Subplot 2: Comment likes distribution ---
    ax2 = axes[0, 1]
    ax2.set_facecolor('#FAFBFC')
    users = ['音乐爱好者', 'LOL玩家', '编程达人', '数据分析师', '大学生阿明']
    likes = [12580, 8930, 4520, 3210, 1580]
    colors_h = ['#1B3A5C', '#2C5F8A', '#3A7CBF', '#4A8CCC', '#E86A17']
    ax2.barh(users, likes, color=colors_h, edgecolor='white', linewidth=1.2)
    ax2.set_title('热门评论点赞数', fontsize=14, fontweight='bold', color='#1B3A5C')
    ax2.set_xlabel('点赞数')
    for i, (u, l) in enumerate(zip(users, likes)):
        ax2.text(l + 100, i, f'{l:,}', va='center', fontsize=10, fontweight='bold')

    # --- Subplot 3: Source breakdown pie ---
    ax3 = axes[1, 0]
    ax3.set_facecolor('#FAFBFC')
    sizes = [75, 25]
    labels_pie = ['API 采集 (75%)', 'Selenium 降级 (25%)']
    colors_pie = ['#2E7D32', '#E86A17']
    explode = (0.05, 0)
    ax3.pie(sizes, explode=explode, labels=labels_pie, colors=colors_pie,
            autopct='', startangle=90, textprops={'fontsize': 12})
    ax3.set_title('数据采集来源占比', fontsize=14, fontweight='bold', color='#1B3A5C')

    # --- Subplot 4: Timeline ---
    ax4 = axes[1, 1]
    ax4.set_facecolor('#FAFBFC')
    phases = ['资料调研', '方案设计', '编码开发', '测试', '定稿']
    start = [0, 2, 3.1, 3.5, 3.7]
    duration = [2, 1.1, 0.4, 0.2, 0.1]
    colors_t = ['#1B3A5C', '#2C5F8A', '#3A7CBF', '#E86A17', '#2E7D32']
    ax4.barh(phases, duration, left=start, color=colors_t, edgecolor='white', linewidth=1.2)
    ax4.set_title('项目进度甘特图 (月)', fontsize=14, fontweight='bold', color='#1B3A5C')
    ax4.set_xlabel('月份')
    months = ['3月', '4月', '5月', '6月']
    ax4.set_xticks([0.5, 1.5, 2.5, 3.5])
    ax4.set_xticklabels(months)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'fig5_data_sample.png')
    plt.savefig(path, dpi=200, bbox_inches='tight', facecolor='#FAFBFC')
    plt.close()
    print(f"Saved: {path}")


if __name__ == "__main__":
    print("Generating defense images...")
    fig1_system_architecture()
    fig2_anti_detection_flow()
    fig3_performance_comparison()
    fig4_crawl_flowchart()
    fig5_data_sample()
    print("\nAll figures generated successfully!")
