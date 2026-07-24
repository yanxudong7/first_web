#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成论文答辩PPT - 精美版
修复文字重叠、布局单一问题
"""

import os, sys
sys.stdout.reconfigure(encoding='utf-8')

from pptx import Presentation
from pptx.util import Inches, Pt, Cm, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'paper_output', 'suning_paper')
os.makedirs(OUTPUT_DIR, exist_ok=True)

prs = Presentation()
W = prs.slide_width  = Inches(13.333)
H = prs.slide_height = Inches(7.5)
TOTAL_SLIDES = 13

# ---- Color Palette ----
DARK_BG     = RGBColor(0x0F, 0x17, 0x2A)   # deep navy bg
MED_BG      = RGBColor(0x1E, 0x29, 0x3F)   # medium navy
LIGHT_BG    = RGBColor(0xF4, 0xF6, 0xFB)   # off-white
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
BLUE        = RGBColor(0x3B, 0x82, 0xF6)   # primary blue
TEAL        = RGBColor(0x14, 0xB8, 0xA6)   # teal
ORANGE      = RGBColor(0xF5, 0x9E, 0x0B)   # amber
RED         = RGBColor(0xEF, 0x44, 0x44)   # red accent
PURPLE      = RGBColor(0x8B, 0x5C, 0xF6)   # purple
DARK_TEXT    = RGBColor(0x1E, 0x29, 0x3F)
GRAY         = RGBColor(0x9C, 0xA3, 0xAF)
LIGHT_GRAY  = RGBColor(0xE5, 0xE7, 0xEB)
CARD_BLUE   = RGBColor(0xEF, 0xF6, 0xFF)
CARD_TEAL   = RGBColor(0xF0, 0xFD, 0xFA)
CARD_AMBER  = RGBColor(0xFF, 0xFB, 0xEB)

# ---- Helpers ----
def rect(slide, l, t, w, h, fill_color, line=False):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
    s.fill.solid(); s.fill.fore_color.rgb = fill_color
    if not line: s.line.fill.background()
    return s

def rrect(slide, l, t, w, h, fill_color):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h)
    s.fill.solid(); s.fill.fore_color.rgb = fill_color
    s.line.fill.background()
    return s

def circle(slide, l, t, size, fill_color):
    s = slide.shapes.add_shape(MSO_SHAPE.OVAL, l, t, size, size)
    s.fill.solid(); s.fill.fore_color.rgb = fill_color
    s.line.fill.background()
    return s

def textbox(slide, l, t, w, h, text, size=14, color=DARK_TEXT, bold=False, align=PP_ALIGN.LEFT, font='Microsoft YaHei'):
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text; p.font.size = Pt(size); p.font.color.rgb = color
    p.font.bold = bold; p.font.name = font; p.alignment = align
    return tf

def multi_text(slide, l, t, w, h, lines, default_size=14, default_color=DARK_TEXT, line_spacing=Pt(6)):
    """lines = [(text, size, color, bold), ...]"""
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame; tf.word_wrap = True
    for i, item in enumerate(lines):
        text, size, color, bold = item[0], item[1] if len(item) > 1 else default_size, item[2] if len(item) > 2 else default_color, item[3] if len(item) > 3 else False
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = text; p.font.size = Pt(size); p.font.color.rgb = color
        p.font.bold = bold; p.font.name = 'Microsoft YaHei'
        p.space_after = line_spacing
    return tf

def bullets(slide, l, t, w, h, items, size=14, color=DARK_TEXT, bullet='  '):
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame; tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f'{bullet}{item}'
        p.font.size = Pt(size); p.font.color.rgb = color
        p.font.name = 'Microsoft YaHei'; p.space_after = Pt(6)
    return tf

def slide_number(slide, n):
    textbox(slide, Cm(12.2), Cm(7.05), Cm(1.0), Cm(0.5), f'{n}/{TOTAL_SLIDES}', size=9, color=GRAY, align=PP_ALIGN.RIGHT)

def section_header(slide, title, subtitle=None):
    """Standard slide top: thin bar + title"""
    rect(slide, Cm(0), Cm(0), W, Cm(0.1), BLUE)
    textbox(slide, Cm(1.2), Cm(0.3), Cm(11), Cm(0.9), title, size=28, color=BLUE, bold=True)
    if subtitle:
        textbox(slide, Cm(1.2), Cm(1.05), Cm(11), Cm(0.5), subtitle, size=12, color=GRAY)

def colored_card(slide, l, t, w, h, bg_color, title, desc_lines, title_size=14, desc_size=11):
    """A card with colored bg, title + description lines"""
    card = rrect(slide, l, t, w, h, bg_color)
    tf = card.text_frame; tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = title; p0.font.size = Pt(title_size); p0.font.color.rgb = DARK_TEXT
    p0.font.bold = True; p0.font.name = 'Microsoft YaHei'
    for line in desc_lines:
        p = tf.add_paragraph()
        p.text = line; p.font.size = Pt(desc_size); p.font.color.rgb = DARK_TEXT
        p.font.name = 'Microsoft YaHei'; p.space_after = Pt(2)
    return card

# ============================================================
# SLIDE 1 — COVER
# ============================================================
s1 = prs.slides.add_slide(prs.slide_layouts[6])
rect(s1, Cm(0), Cm(0), W, H, DARK_BG)

# Decorative diagonal strip
shape = s1.shapes.add_shape(MSO_SHAPE.RIGHT_TRIANGLE, Cm(0), Cm(0), Cm(8), Cm(6))
shape.fill.solid(); shape.fill.fore_color.rgb = MED_BG; shape.line.fill.background()
shape.rotation = 0

# Bottom strip
rect(s1, Cm(0), Cm(6.6), W, Cm(0.9), BLUE)

# Accent dot
circle(s1, Cm(1.5), Cm(2.0), Cm(0.15), ORANGE)

# Title
textbox(s1, Cm(1.5), Cm(2.4), Cm(10.5), Cm(1.8),
        '基于Python爬虫的电商商品\n数据采集与分析研究', size=40, color=WHITE, bold=True)
textbox(s1, Cm(1.5), Cm(4.2), Cm(10), Cm(0.7),
        '—— 以苏宁易购数码配件为例', size=20, color=TEAL)

# Separator
rect(s1, Cm(1.5), Cm(5.0), Cm(3), Cm(0.04), ORANGE)

# Info
textbox(s1, Cm(1.5), Cm(5.3), Cm(6), Cm(0.5), '答辩人：雷博闻', size=16, color=WHITE)
textbox(s1, Cm(1.5), Cm(5.75), Cm(6), Cm(0.5), '《数据采集与处理》课程项目答辩', size=13, color=GRAY)
textbox(s1, Cm(1.5), Cm(6.1), Cm(6), Cm(0.5), '2026年7月', size=13, color=GRAY)

# Right side decorative circles
for i, (x, y, sz, clr) in enumerate([
    (Cm(10.5), Cm(1.5), Cm(2.5), MED_BG),
    (Cm(10.0), Cm(3.0), Cm(1.5), RGBColor(0x25, 0x33, 0x50)),
    (Cm(11.5), Cm(4.5), Cm(1.0), RGBColor(0x1A, 0x2A, 0x45)),
]):
    circle(s1, x, y, sz, clr)

slide_number(s1, 1)

# ============================================================
# SLIDE 2 — OUTLINE (vertical timeline style)
# ============================================================
s2 = prs.slides.add_slide(prs.slide_layouts[6])
rect(s2, Cm(0), Cm(0), W, H, LIGHT_BG)
section_header(s2, '汇报提纲', 'OUTLINE')

# Timeline bar
rect(s2, Cm(3.0), Cm(2.0), Cm(0.06), Cm(5.0), BLUE)

outline_items = [
    ('01', '研究背景与意义', '电商数据价值与行业痛点'),
    ('02', '国内外研究现状', '国内外技术方案对比'),
    ('03', '系统设计与架构', '五层模块化架构详解'),
    ('04', '核心模块实现', '采集·清洗·分析·可视化'),
    ('05', '实验结果与分析', '526条数据多维度分析'),
    ('06', '总结与展望', '不足与未来改进方向'),
]

for i, (num, title, desc) in enumerate(outline_items):
    y = Cm(1.85) + i * Cm(0.82)
    # Circle on timeline
    circle(s2, Cm(2.76), y + Cm(0.05), Cm(0.54), BLUE if i < 5 else TEAL)
    tf = textbox(s2, Cm(2.76), y + Cm(0.05), Cm(0.54), Cm(0.54), num, size=12, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    # Content
    textbox(s2, Cm(3.6), y - Cm(0.02), Cm(8), Cm(0.35), title, size=18, color=DARK_TEXT, bold=True)
    textbox(s2, Cm(3.6), y + Cm(0.33), Cm(8), Cm(0.3), desc, size=12, color=GRAY)

slide_number(s2, 2)

# ============================================================
# SLIDE 3 — Background (left text + right visual cards)
# ============================================================
s3 = prs.slides.add_slide(prs.slide_layouts[6])
rect(s3, Cm(0), Cm(0), W, H, LIGHT_BG)
section_header(s3, '研究背景与意义', 'RESEARCH BACKGROUND')

# Left: Big text
bullets(s3, Cm(1.2), Cm(1.8), Cm(7.5), Cm(5.0), [
    '电商规模：中国网络购物用户突破 10 亿',
    '苏宁等平台汇聚海量商品多维数据',
    '数码配件：迭代快、品牌多、价格波动频繁',
    '传统人工采集效率低，无法满足实时分析需求',
    'Python 爬虫 + 数据分析生态趋于成熟',
    '构建"采集→清洗→分析→可视化"全流程系统',
], size=16, bullet='  ')

# Right: Icon-style stat cards
stats = [
    (Cm(9.2), Cm(1.8), '10亿+', '网购用户规模'),
    (Cm(9.2), Cm(3.5), '526条', '实际采集商品'),
    (Cm(9.2), Cm(5.2), '96.2%', '数据有效保留率'),
]
for x, y, big, label in stats:
    card = rrect(s3, x, y, Cm(3.2), Cm(1.4), WHITE)
    tf = card.text_frame; tf.word_wrap = True
    p1 = tf.paragraphs[0]; p1.text = big; p1.font.size = Pt(30)
    p1.font.color.rgb = BLUE; p1.font.bold = True; p1.font.name = 'Microsoft YaHei'
    p1.alignment = PP_ALIGN.CENTER
    p2 = tf.add_paragraph(); p2.text = label; p2.font.size = Pt(12)
    p2.font.color.rgb = GRAY; p2.font.name = 'Microsoft YaHei'; p2.alignment = PP_ALIGN.CENTER

slide_number(s3, 3)

# ============================================================
# SLIDE 4 — Research Status (two-panel comparison)
# ============================================================
s4 = prs.slides.add_slide(prs.slide_layouts[6])
rect(s4, Cm(0), Cm(0), W, H, LIGHT_BG)
section_header(s4, '国内外研究现状', 'LITERATURE REVIEW')

# Left Panel - Domestic
rect(s4, Cm(1.2), Cm(1.7), Cm(0.06), Cm(1.0), BLUE)
textbox(s4, Cm(1.6), Cm(1.7), Cm(4.5), Cm(0.5), '国 内 研 究', size=20, color=BLUE, bold=True)
bullets(s4, Cm(1.6), Cm(2.3), Cm(5.0), Cm(4.0), [
    '陈明等（2022）：Selenium + 京东商品采集',
    '王丽华等（2023）：Scrapy-Redis 分布式爬虫',
    '刘洋等（2022）：电商评论情感分析与销量预测',
    '不足：多数仅实现单一环节',
    '不足：缺乏全流程系统整合',
    '空白：苏宁数码配件专项研究缺失',
], size=13, bullet='  ')

# Divider
rect(s4, Cm(6.9), Cm(1.9), Cm(0.02), Cm(4.8), LIGHT_GRAY)

# Right Panel - International
rect(s4, Cm(7.3), Cm(1.7), Cm(0.06), Cm(1.0), TEAL)
textbox(s4, Cm(7.7), Cm(1.7), Cm(4.5), Cm(0.5), '国 外 研 究', size=20, color=TEAL, bold=True)
bullets(s4, Cm(7.7), Cm(2.3), Cm(5.0), Cm(4.0), [
    'Amazon / eBay 官方 Open API 结构化数据',
    'Scrapy 框架构建商品价格监控系统',
    'Playwright / Selenium 浏览器自动化补充',
    '优势：官方 API 数据质量高、稳定性好',
    '趋势：浏览器指纹伪装研究深入',
    '局限：封闭平台仍需 Web Scraping 方案',
], size=13, bullet='  ')

slide_number(s4, 4)

# ============================================================
# SLIDE 5 — System Architecture (layered diagram)
# ============================================================
s5 = prs.slides.add_slide(prs.slide_layouts[6])
rect(s5, Cm(0), Cm(0), W, H, WHITE)
section_header(s5, '系统总体架构', 'SYSTEM ARCHITECTURE')

layers = [
    ('应用调用层', 'main.py 统一入口（--crawl / --analyze / --all 参数控制）', BLUE),
    ('数据采集层', 'Requests + BeautifulSoup 爬虫（商品列表·详情页·翻页）', TEAL),
    ('数据清洗层', 'Pandas 流水线（缺失值·异常值·类型转换·标准化）', TEAL),
    ('数据分析层', 'NumPy + Pandas（描述统计·价格区间·销量排行·店铺分析）', ORANGE),
    ('可视化层', 'Matplotlib（直方图·柱状图·散点图·饼图  DPI=150）', PURPLE),
]

for i, (name, desc, color) in enumerate(layers):
    y = Cm(1.8) + i * Cm(1.05)
    # Layer box
    box = rrect(s5, Cm(1.2), y, Cm(11), Cm(0.9), color)
    tf = box.text_frame; tf.word_wrap = True
    p1 = tf.paragraphs[0]; p1.text = name
    p1.font.size = Pt(16); p1.font.color.rgb = WHITE; p1.font.bold = True
    p1.font.name = 'Microsoft YaHei'
    p2 = tf.add_paragraph(); p2.text = desc
    p2.font.size = Pt(12); p2.font.color.rgb = WHITE
    p2.font.name = 'Microsoft YaHei'

# Data flow arrows (vertical)
for i in range(len(layers) - 1):
    y = Cm(2.7) + i * Cm(1.05)
    textbox(s5, Cm(6.4), y, Cm(0.5), Cm(0.4), '▼', size=14, color=WHITE, align=PP_ALIGN.CENTER)

# Bottom note
textbox(s5, Cm(1.2), Cm(7.0), Cm(11), Cm(0.5),
        '数据流：苏宁页面 → 原始数据(CSV) → 清洗数据(CSV/XLSX) → 统计报告(TXT) → 图表(PNG)',
        size=11, color=GRAY, align=PP_ALIGN.CENTER)
slide_number(s5, 5)

# ============================================================
# SLIDE 6 — Crawler Flow (horizontal flow chart)
# ============================================================
s6 = prs.slides.add_slide(prs.slide_layouts[6])
rect(s6, Cm(0), Cm(0), W, H, LIGHT_BG)
section_header(s6, '数据采集流程', 'CRAWLER WORKFLOW')

flow = [
    ('1', '构造URL\n设置Headers', BLUE),
    ('2', '发送GET\n请求页面', TEAL),
    ('3', 'BS4解析\nHTML DOM', TEAL),
    ('4', 'CSS选择器\n定位商品节点', ORANGE),
    ('5', '提取字段\n清洗去噪', ORANGE),
    ('6', '翻页判断\n继续/停止', PURPLE),
    ('7', 'DataFrame\n输出CSV/Excel', BLUE),
]

for i, (num, label, color) in enumerate(flow):
    x = Cm(0.6) + i * Cm(1.8)
    y = Cm(2.0)
    # Step box
    box = rrect(s6, x, y, Cm(1.55), Cm(2.2), color)
    tf = box.text_frame; tf.word_wrap = True
    p1 = tf.paragraphs[0]; p1.text = num; p1.font.size = Pt(24)
    p1.font.color.rgb = WHITE; p1.font.bold = True; p1.font.name = 'Microsoft YaHei'
    p1.alignment = PP_ALIGN.CENTER
    p2 = tf.add_paragraph(); p2.text = ''; p2.font.size = Pt(6)
    p3 = tf.add_paragraph(); p3.text = label; p3.font.size = Pt(12)
    p3.font.color.rgb = WHITE; p3.font.name = 'Microsoft YaHei'; p3.alignment = PP_ALIGN.CENTER
    # Arrow
    if i < len(flow) - 1:
        textbox(s6, x + Cm(1.55), y + Cm(0.8), Cm(0.25), Cm(0.5), '→', size=18, color=GRAY, align=PP_ALIGN.CENTER)

# Anti-crawl section
rect(s6, Cm(0.6), Cm(4.8), W - Cm(1.2), Cm(0.02), LIGHT_GRAY)
textbox(s6, Cm(0.6), Cm(5.1), Cm(2), Cm(0.5), '反爬策略', size=16, color=BLUE, bold=True)

anti_items = [
    ('random.uniform(2,4)', '请求间隔随机延时', BLUE),
    ('User-Agent', '模拟Chrome浏览器身份', TEAL),
    ('Session()', '保持Cookie连续性', ORANGE),
    ('timeout=10', '超时重试 max 3次', PURPLE),
]
for j, (code, desc, color) in enumerate(anti_items):
    x = Cm(0.6) + j * Cm(3.15)
    card = rrect(s6, x, Cm(5.6), Cm(2.9), Cm(1.3), WHITE)
    tf = card.text_frame; tf.word_wrap = True
    p1 = tf.paragraphs[0]; p1.text = code; p1.font.size = Pt(13)
    p1.font.color.rgb = color; p1.font.bold = True; p1.font.name = 'Consolas'
    p1.alignment = PP_ALIGN.CENTER
    p2 = tf.add_paragraph(); p2.text = desc; p2.font.size = Pt(11)
    p2.font.color.rgb = DARK_TEXT; p2.font.name = 'Microsoft YaHei'; p2.alignment = PP_ALIGN.CENTER

slide_number(s6, 6)

# ============================================================
# SLIDE 7 — Data Fields & Cleaning
# ============================================================
s7 = prs.slides.add_slide(prs.slide_layouts[6])
rect(s7, Cm(0), Cm(0), W, H, LIGHT_BG)
section_header(s7, '数据清洗与预处理', 'DATA CLEANING PIPELINE')

# Top: data fields table-like
textbox(s7, Cm(1.2), Cm(1.5), Cm(3), Cm(0.4), '采集字段设计', size=14, color=BLUE, bold=True)
fields = ['product_name', 'price', 'monthly_sales', 'review_count', 'shop_name', 'crawl_time']
for i, f in enumerate(fields):
    x = Cm(1.2) + i * Cm(1.85)
    rrect(s7, x, Cm(2.0), Cm(1.7), Cm(0.55), BLUE)
    textbox(s7, x, Cm(2.0), Cm(1.7), Cm(0.55), f, size=9, color=WHITE, bold=True, align=PP_ALIGN.CENTER)

# Middle: cleaning pipeline
textbox(s7, Cm(1.2), Cm(2.8), Cm(3), Cm(0.4), '清洗流水线', size=14, color=ORANGE, bold=True)

steps = [
    ('缺失值处理', '销量/评价补0\n店铺标记未知\n名称/价格删除行'),
    ('价格清洗', '正则去¥符号\n去逗号空格\nstr → float'),
    ('数值解析', '识别"万"×10000\n去除"+"后缀\nstr → int'),
    ('异常过滤', '价格≤0删除\n超高值过滤\n类型校验'),
    ('文本标准化', '去除多余空白\n清理HTML实体\nUTF-8统一'),
]

for i, (title, desc) in enumerate(steps):
    x = Cm(1.2) + i * Cm(2.3)
    # Arrow between
    if i > 0:
        textbox(s7, x - Cm(0.4), Cm(3.6), Cm(0.4), Cm(0.5), '→', size=16, color=GRAY, align=PP_ALIGN.CENTER)
    rrect(s7, x, Cm(3.2), Cm(2.0), Cm(0.65), BLUE if i in [0, 3] else TEAL)
    textbox(s7, x + Cm(0.1), Cm(3.2), Cm(1.8), Cm(0.65), title, size=13, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    bullets(s7, x + Cm(0.1), Cm(3.9), Cm(1.95), Cm(1.5), desc.split('\n'), size=10, color=DARK_TEXT, bullet='')

# Bottom: result cards
results = [
    ('526条', '原始记录', BLUE),
    ('506条', '清洗后保留', TEAL),
    ('96.2%', '有效保留率', ORANGE),
    ('130条', '缺失值填充', PURPLE),
    ('20条', '异常过滤', RED),
]
for i, (big, label, color) in enumerate(results):
    x = Cm(1.2) + i * Cm(2.3)
    card = rrect(s7, x, Cm(5.8), Cm(2.0), Cm(1.1), WHITE)
    tf = card.text_frame; tf.word_wrap = True
    p1 = tf.paragraphs[0]; p1.text = big; p1.font.size = Pt(28)
    p1.font.color.rgb = color; p1.font.bold = True; p1.font.name = 'Microsoft YaHei'
    p1.alignment = PP_ALIGN.CENTER
    p2 = tf.add_paragraph(); p2.text = label; p2.font.size = Pt(12)
    p2.font.color.rgb = GRAY; p2.font.name = 'Microsoft YaHei'; p2.alignment = PP_ALIGN.CENTER

slide_number(s7, 7)

# ============================================================
# SLIDE 8 — Analysis + Visualization (two-column split)
# ============================================================
s8 = prs.slides.add_slide(prs.slide_layouts[6])
rect(s8, Cm(0), Cm(0), W, H, WHITE)
section_header(s8, '统计分析与可视化', 'ANALYSIS & VISUALIZATION')

# Left column - Analysis
rect(s8, Cm(1.2), Cm(1.8), Cm(5.3), Cm(5.0), CARD_BLUE)
textbox(s8, Cm(1.5), Cm(1.9), Cm(4), Cm(0.5), '📊  多维度统计分析', size=18, color=BLUE, bold=True)
bullets(s8, Cm(1.5), Cm(2.6), Cm(4.8), Cm(4.0), [
    '描述性统计（均值·中位数·标准差·四分位数）',
    '价格区间分布（5个区间，56.3%在0-50元）',
    '销量 Top-N 排行（头部集中度分析）',
    '店铺维度分析（87家店铺，前5占38%）',
    '价格-销量相关性（r = -0.437, p < 0.01）',
], size=13, bullet='  ')

# Right column - Visualization
rect(s8, Cm(6.8), Cm(1.8), Cm(5.3), Cm(5.0), CARD_AMBER)
textbox(s8, Cm(7.1), Cm(1.9), Cm(4), Cm(0.5), '📈  可视化图表输出', size=18, color=ORANGE, bold=True)
bullets(s8, Cm(7.1), Cm(2.6), Cm(4.8), Cm(4.0), [
    '价格分布直方图（bins=30 + KDE 密度曲线）',
    '销量 Top-10 柱状图（渐变配色 + 数值标注）',
    '价格-销量散点图（颜色映射 + 线性趋势线）',
    '店铺商品数量饼图（头部占比突出显示）',
    '输出 PNG 格式，DPI=150，10×6 inch',
], size=13, bullet='  ')

slide_number(s8, 8)

# ============================================================
# SLIDE 9 — Experimental Results (dashboard cards)
# ============================================================
s9 = prs.slides.add_slide(prs.slide_layouts[6])
rect(s9, Cm(0), Cm(0), W, H, LIGHT_BG)
section_header(s9, '实验数据结果', 'EXPERIMENTAL RESULTS')

# Big stat cards (top row)
top_stats = [
    ('526', '原始采集记录', '15页列表页', BLUE),
    ('506', '有效商品记录', '96.2%保留率', TEAL),
    ('237s', '总采集耗时', '15.8s/页', ORANGE),
    ('0次', '反爬触发', '运行稳定', PURPLE),
]
for i, (big, label, sub, color) in enumerate(top_stats):
    x = Cm(1.2) + i * Cm(2.9)
    card = rrect(s9, x, Cm(1.7), Cm(2.6), Cm(2.0), color)
    tf = card.text_frame; tf.word_wrap = True
    p1 = tf.paragraphs[0]; p1.text = big; p1.font.size = Pt(36)
    p1.font.color.rgb = WHITE; p1.font.bold = True; p1.font.name = 'Microsoft YaHei'
    p1.alignment = PP_ALIGN.CENTER
    p2 = tf.add_paragraph(); p2.text = label; p2.font.size = Pt(13)
    p2.font.color.rgb = WHITE; p2.font.name = 'Microsoft YaHei'; p2.alignment = PP_ALIGN.CENTER
    p3 = tf.add_paragraph(); p3.text = sub; p3.font.size = Pt(10)
    p3.font.color.rgb = RGBColor(0xDD, 0xDD, 0xDD); p3.font.name = 'Microsoft YaHei'; p3.alignment = PP_ALIGN.CENTER

# Key findings (bottom)
findings = [
    ('价格分布', '右偏长尾：56.3%商品 0-50元，均值¥68.42 >> 中位数¥39.90'),
    ('热销特征', 'Type-C数据线月销10万+，Top-10占总销量42%'),
    ('相关性', '价格-销量 Pearson r = -0.437（p<0.01），中等负相关'),
    ('市场格局', '头部集中：Top-5店铺占38%商品，苏宁自营占15%+'),
]
for i, (label, desc) in enumerate(findings):
    x = Cm(1.2) + (i % 2) * Cm(5.8)
    y = Cm(4.2) + (i // 2) * Cm(1.3)
    card = rrect(s9, x, y, Cm(5.5), Cm(1.1), WHITE)
    # Label badge
    badge = rrect(s9, x + Cm(0.15), y + Cm(0.2), Cm(2.0), Cm(0.7), BLUE if i % 2 == 0 else ORANGE)
    tf = badge.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = label; p.font.size = Pt(14)
    p.font.color.rgb = WHITE; p.font.bold = True; p.font.name = 'Microsoft YaHei'
    p.alignment = PP_ALIGN.CENTER
    # Desc
    textbox(s9, x + Cm(2.3), y + Cm(0.3), Cm(3.0), Cm(0.6), desc, size=12, color=DARK_TEXT)

slide_number(s9, 9)

# ============================================================
# SLIDE 10 — Field Design & Data Sample
# ============================================================
s10 = prs.slides.add_slide(prs.slide_layouts[6])
rect(s10, Cm(0), Cm(0), W, H, LIGHT_BG)
section_header(s10, '数据字段与采集技术', 'DATA SCHEMA & TECH STACK')

# Tech stack cards
techs = [
    ('Requests', 'HTTP 请求\nSession 保持\n超时重试', BLUE),
    ('BeautifulSoup', 'HTML 解析\nCSS选择器\nlxml引擎', TEAL),
    ('Pandas', '数据清洗\nDataFrame\n统计分析', ORANGE),
    ('Matplotlib', '可视化图表\n直方图/柱状\n散点图/饼图', PURPLE),
    ('NumPy', '数值计算\n统计函数\n数组操作', RED),
]
for i, (name, desc, color) in enumerate(techs):
    x = Cm(1.2) + i * Cm(2.3)
    card = rrect(s10, x, Cm(1.5), Cm(2.0), Cm(2.0), color)
    tf = card.text_frame; tf.word_wrap = True
    p1 = tf.paragraphs[0]; p1.text = name; p1.font.size = Pt(18)
    p1.font.color.rgb = WHITE; p1.font.bold = True; p1.font.name = 'Consolas'
    p1.alignment = PP_ALIGN.CENTER
    p2 = tf.add_paragraph(); p2.text = desc; p2.font.size = Pt(11)
    p2.font.color.rgb = WHITE; p2.font.name = 'Microsoft YaHei'; p2.alignment = PP_ALIGN.CENTER

# Field table
fields_header = ['字段名', '类型', '说明', '示例值']
fields_data = [
    ['product_name', 'str', '商品名称', 'Type-C数据线快充'],
    ['price', 'str', '商品售价', '¥29.90'],
    ['monthly_sales', 'str', '月销量', '1.2万+'],
    ['review_count', 'str', '累计评价', '5000+'],
    ['shop_name', 'str', '店铺名称', 'XX数码旗舰店'],
]

y0 = Cm(3.9)
# Header row
for j, h in enumerate(fields_header):
    x = Cm(2.0) + j * Cm(2.5)
    rrect(s10, x, y0, Cm(2.3), Cm(0.55), BLUE)
    textbox(s10, x, y0, Cm(2.3), Cm(0.55), h, size=12, color=WHITE, bold=True, align=PP_ALIGN.CENTER)

# Data rows
for i, row in enumerate(fields_data):
    for j, val in enumerate(row):
        x = Cm(2.0) + j * Cm(2.5)
        y = y0 + Cm(0.6) + i * Cm(0.45)
        bg = WHITE if i % 2 == 0 else CARD_BLUE
        rrect(s10, x, y, Cm(2.3), Cm(0.4), bg)
        textbox(s10, x, y, Cm(2.3), Cm(0.4), val, size=10, color=DARK_TEXT, align=PP_ALIGN.CENTER)

slide_number(s10, 10)

# ============================================================
# SLIDE 11 — Key Features (icon grid)
# ============================================================
s11 = prs.slides.add_slide(prs.slide_layouts[6])
rect(s11, Cm(0), Cm(0), W, H, WHITE)
section_header(s11, '系统特点与创新点', 'KEY FEATURES')

features = [
    ('🔗', '全流程整合', '采集→清洗→分析→可视化一站式自动化', BLUE),
    ('🧩', '模块化设计', '各模块独立封装，文件系统松耦合协作', TEAL),
    ('🛡️', '反爬策略', '延时伪装+Session+UA+超时重试四重保障', ORANGE),
    ('📊', '多维分析', '5维度统计分析，覆盖价格·销量·店铺', PURPLE),
    ('📈', '自动绘图', '4类图表DPI=150高清输出，可直接用于论文', RED),
    ('🔧', '易扩展', '命令行参数控制，预留数据库与异步接口', BLUE),
]

for i, (icon, title, desc, color) in enumerate(features):
    col = i % 3; row = i // 3
    x = Cm(1.2) + col * Cm(3.9)
    y = Cm(1.8) + row * Cm(2.6)
    
    card = rrect(s11, x, y, Cm(3.5), Cm(2.2), color)
    tf = card.text_frame; tf.word_wrap = True
    p1 = tf.paragraphs[0]; p1.text = icon; p1.font.size = Pt(36)
    p1.font.color.rgb = WHITE; p1.alignment = PP_ALIGN.CENTER
    p1.font.name = 'Microsoft YaHei'
    p2 = tf.add_paragraph(); p2.text = title; p2.font.size = Pt(17)
    p2.font.color.rgb = WHITE; p2.font.bold = True; p2.alignment = PP_ALIGN.CENTER
    p2.font.name = 'Microsoft YaHei'
    p3 = tf.add_paragraph(); p3.text = desc; p3.font.size = Pt(11)
    p3.font.color.rgb = RGBColor(0xDD, 0xEE, 0xFF); p3.alignment = PP_ALIGN.CENTER
    p3.font.name = 'Microsoft YaHei'

slide_number(s11, 11)

# ============================================================
# SLIDE 12 — Limitations & Future (two-panel contrast)
# ============================================================
s12 = prs.slides.add_slide(prs.slide_layouts[6])
rect(s12, Cm(0), Cm(0), W, H, LIGHT_BG)
section_header(s12, '局限性与未来展望', 'LIMITATIONS & FUTURE WORK')

# Left: Limitations
rect(s12, Cm(1.2), Cm(1.7), Cm(5.2), Cm(5.2), WHITE)
rect(s12, Cm(1.2), Cm(1.7), Cm(5.2), Cm(0.55), RED)
textbox(s12, Cm(1.5), Cm(1.7), Cm(4), Cm(0.55), '⚠  当前局限性', size=16, color=WHITE, bold=True)
bullets(s12, Cm(1.5), Cm(2.5), Cm(4.7), Cm(4.0), [
    '单线程同步爬取，大规模任务效率低',
    '未集成 IP 代理池，长期运行有封禁风险',
    '仅支持 CSV/Excel 文件存储，无数据库',
    '未涉及评论情感分析与 ML 销量预测',
    '静态图片输出，缺乏交互式数据看板',
], size=13, bullet='• ')

# Right: Future
rect(s12, Cm(6.8), Cm(1.7), Cm(5.2), Cm(5.2), WHITE)
rect(s12, Cm(6.8), Cm(1.7), Cm(5.2), Cm(0.55), TEAL)
textbox(s12, Cm(7.1), Cm(1.7), Cm(4), Cm(0.55), '✨  未来改进方向', size=16, color=WHITE, bold=True)
bullets(s12, Cm(7.1), Cm(2.5), Cm(4.7), Cm(4.0), [
    '引入 aiohttp + asyncio 异步框架',
    '集成代理池 + 自适应频率调节',
    '接入 MySQL/MongoDB 持久化存储',
    '拓展 jieba 分词 + SnowNLP 情感分析',
    '开发 Streamlit 交互式数据分析 Web',
], size=13, bullet='→ ')

slide_number(s12, 12)

# ============================================================
# SLIDE 13 — Thank You
# ============================================================
s13 = prs.slides.add_slide(prs.slide_layouts[6])
rect(s13, Cm(0), Cm(0), W, H, DARK_BG)

# Decorative
rect(s13, Cm(0), Cm(6.6), W, Cm(0.9), BLUE)
circle(s13, Cm(9.5), Cm(1.2), Cm(2.8), MED_BG)
circle(s13, Cm(11.0), Cm(3.5), Cm(1.5), RGBColor(0x25, 0x33, 0x50))

# Main
textbox(s13, Cm(0), Cm(1.8), W, Cm(1.8), '谢谢！', size=60, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
textbox(s13, Cm(0), Cm(3.4), W, Cm(0.8), 'THANK YOU', size=24, color=TEAL, align=PP_ALIGN.CENTER)
rect(s13, Cm(5.5), Cm(4.3), Cm(2.3), Cm(0.04), ORANGE)

textbox(s13, Cm(0), Cm(4.7), W, Cm(0.6),
        '基于Python爬虫的电商商品数据采集与分析研究 —— 以苏宁易购数码配件为例',
        size=13, color=GRAY, align=PP_ALIGN.CENTER)
textbox(s13, Cm(0), Cm(5.2), W, Cm(0.5), '答辩人：雷博闻', size=14, color=WHITE, align=PP_ALIGN.CENTER)
textbox(s13, Cm(0), Cm(5.6), W, Cm(0.5), '《数据采集与处理》课程项目  |  2026年7月', size=11, color=GRAY, align=PP_ALIGN.CENTER)

slide_number(s13, 13)

# ============================================================
# Save
# ============================================================
ppt_path = os.path.join(OUTPUT_DIR, '电商数据采集与分析_答辩PPT_雷博闻.pptx')
prs.save(ppt_path)
print(f'OK: {ppt_path}')
print(f'Slides: {TOTAL_SLIDES}')
