#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""用 PowerPoint COM 创建专业答辩PPT"""

import os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
import win32com.client
from win32com.client import constants as C

OUTPUT = r'C:\Users\suandetian\.openclaw\workspace\paper_output\suning_paper\电商数据采集与分析_答辩PPT_雷博闻_v2.pptx'

ppt = win32com.client.Dispatch('PowerPoint.Application')
ppt.WindowState = 2  # minimized
pres = ppt.Presentations.Add()

# 16:9
pres.PageSetup.SlideWidth = 960
pres.PageSetup.SlideHeight = 540

# Colors (RGB)
DARK_BG   = 0x1A1A2E
BLUE      = 0x3B82F6
TEAL      = 0x14B8A6
ORANGE    = 0xF59E0B
WHITE     = 0xFFFFFF
BLACK     = 0x1E293B
GRAY      = 0x9CA3AF
LIGHT_BG  = 0xF4F6FB

def add_slide():
    return pres.Slides.Add(pres.Slides.Count + 1, C.ppLayoutBlank)

def add_shape(slide, shape_type, left, top, width, height):
    return slide.Shapes.AddShape(shape_type, left, top, width, height)

def set_fill(shape, color, transparency=0):
    shape.Fill.Solid()
    shape.Fill.ForeColor.RGB = color
    shape.Fill.Transparency = transparency
    shape.Line.Visible = False

def add_text_box(slide, left, top, width, height, text, font_size=14, color=BLACK, bold=False, align=C.ppAlignLeft, font_name='Microsoft YaHei'):
    tb = slide.Shapes.AddTextbox(C.msoTextOrientationHorizontal, left, top, width, height)
    tf = tb.TextFrame; tf.WordWrap = True
    tf.TextRange.Text = text
    tf.TextRange.Font.Size = font_size
    tf.TextRange.Font.Color.RGB = color
    tf.TextRange.Font.Bold = bold
    tf.TextRange.Font.Name = font_name
    tf.TextRange.ParagraphFormat.Alignment = align
    return tb

def add_rounded_rect(slide, left, top, width, height, fill_color, text='', font_size=12, text_color=WHITE, bold=False, align=C.ppAlignCenter):
    s = add_shape(slide, C.msoShapeRoundedRectangle, left, top, width, height)
    set_fill(s, fill_color)
    if text:
        s.TextFrame.TextRange.Text = text
        s.TextFrame.TextRange.Font.Size = font_size
        s.TextFrame.TextRange.Font.Color.RGB = text_color
        s.TextFrame.TextRange.Font.Bold = bold
        s.TextFrame.TextRange.ParagraphFormat.Alignment = align
        s.TextFrame.TextRange.Font.Name = 'Microsoft YaHei'
    return s

def add_circle(slide, left, top, size, fill_color, text='', font_size=12, text_color=WHITE):
    s = add_shape(slide, C.msoShapeOval, left, top, size, size)
    set_fill(s, fill_color)
    if text:
        s.TextFrame.TextRange.Text = text
        s.TextFrame.TextRange.Font.Size = font_size
        s.TextFrame.TextRange.Font.Color.RGB = text_color
        s.TextFrame.TextRange.Font.Bold = True
        s.TextFrame.TextRange.ParagraphFormat.Alignment = C.ppAlignCenter
        s.TextFrame.TextRange.Font.Name = 'Microsoft YaHei'
    return s

def page_number(slide, n, total=13):
    add_text_box(slide, 880, 510, 70, 20, f'{n}/{total}', font_size=8, color=GRAY, align=C.ppAlignRight)

# ================================================================
# SLIDE 1 — COVER
# ================================================================
s = add_slide()
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 540)
set_fill(s.Shapes(1), DARK_BG)

# Right decoration
add_circle(s, 700, 15, 220, 0x1E293F)
add_circle(s, 800, 200, 120, 0x253350)

# Bottom bar
add_shape(s, C.msoShapeRectangle, 0, 470, 960, 70)
set_fill(s.Shapes(s.Shapes.Count), BLUE)

# Title
add_text_box(s, 40, 140, 620, 120, '基于Python爬虫的\n电商商品数据采集与分析研究', font_size=32, color=WHITE, bold=True)
add_text_box(s, 40, 270, 500, 40, '—— 以苏宁易购数码配件为例', font_size=16, color=TEAL)

# Separator
add_shape(s, C.msoShapeRectangle, 40, 330, 160, 3)
set_fill(s.Shapes(s.Shapes.Count), ORANGE)

# Info
add_text_box(s, 40, 355, 400, 30, '答辩人：雷博闻', font_size=14, color=WHITE)
add_text_box(s, 40, 385, 400, 25, '《数据采集与处理》课程项目答辩', font_size=11, color=GRAY)
add_text_box(s, 40, 410, 400, 25, '2026年7月', font_size=11, color=GRAY)

page_number(s, 1)

# ================================================================
# SLIDE 2 — OUTLINE
# ================================================================
s = add_slide()
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 540)
set_fill(s.Shapes(1), LIGHT_BG)
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 6)
set_fill(s.Shapes(s.Shapes.Count), BLUE)

add_text_box(s, 40, 15, 500, 45, '汇报提纲', font_size=24, color=BLUE, bold=True)
add_text_box(s, 40, 55, 500, 25, 'OUTLINE', font_size=11, color=GRAY)

# Timeline line
add_shape(s, C.msoShapeRectangle, 180, 105, 3, 390)
set_fill(s.Shapes(s.Shapes.Count), BLUE, 70)

items = [
    ('01', '研究背景与意义', '电商数据价值·行业痛点·技术基础'),
    ('02', '国内外研究现状', '国内外技术方案对比·研究空白'),
    ('03', '系统设计与架构', '五层模块化架构·数据流路径'),
    ('04', '核心模块实现', '采集·清洗·分析·可视化'),
    ('05', '实验结果与分析', '526条数据·多维分析·可视化'),
    ('06', '总结与展望', '局限分析·未来改进方向'),
]
for i, (num, title, desc) in enumerate(items):
    y = 100 + i * 63
    add_circle(s, 160, y+8, 43, BLUE if i < 5 else TEAL, num, 11, WHITE)
    add_text_box(s, 220, y+2, 500, 28, title, font_size=16, color=BLACK, bold=True)
    add_text_box(s, 220, y+30, 500, 20, desc, font_size=10, color=GRAY)

page_number(s, 2)

# ================================================================
# SLIDE 3 — BACKGROUND
# ================================================================
s = add_slide()
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 540)
set_fill(s.Shapes(1), LIGHT_BG)
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 6)
set_fill(s.Shapes(s.Shapes.Count), BLUE)
add_text_box(s, 40, 15, 700, 45, '研究背景与意义', font_size=24, color=BLUE, bold=True)

# Left text
bullets_text = (
    '• 中国网络购物用户突破10亿，电商数据蕴含巨大价值\n\n'
    '• 数码配件：产品迭代快、品牌多、价格波动频繁\n\n'
    '• 传统人工采集效率低下，无法满足实时分析需求\n\n'
    '• Python 爬虫+数据分析生态（Requests/BS4/Pandas/Matplotlib）趋于成熟\n\n'
    '• 目标：构建"采集→清洗→分析→可视化"全流程自动化系统'
)
add_text_box(s, 45, 90, 600, 400, bullets_text, font_size=15, color=BLACK)
add_text_box(s, 45, 70, 400, 25, 'RESEARCH BACKGROUND', font_size=11, color=GRAY)

# Right stat cards
stats = [('10亿+', '网购用户规模', BLUE), ('526条', '采集商品数', TEAL), ('96.2%', '有效保留率', ORANGE)]
for i, (big, label, color) in enumerate(stats):
    x = 680; y = 90 + i * 140
    add_rounded_rect(s, x, y, 240, 115, color)
    add_text_box(s, x, y+8, 240, 55, big, font_size=32, color=WHITE, bold=True, align=C.ppAlignCenter)
    add_text_box(s, x, y+65, 240, 30, label, font_size=12, color=WHITE, align=C.ppAlignCenter)

page_number(s, 3)

# ================================================================
# SLIDE 4 — RESEARCH STATUS
# ================================================================
s = add_slide()
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 540)
set_fill(s.Shapes(1), LIGHT_BG)
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 6)
set_fill(s.Shapes(s.Shapes.Count), BLUE)
add_text_box(s, 40, 15, 400, 45, '国内外研究现状', font_size=24, color=BLUE, bold=True)

# Left: Domestic
add_rounded_rect(s, 35, 85, 435, 28, BLUE, '国 内 研 究', 13, WHITE, True)
domestic = (
    '• 陈明等（2022）：Selenium + 京东商品信息采集\n\n'
    '• 王丽华等（2023）：Scrapy-Redis 分布式电商爬虫\n\n'
    '• 刘洋等（2022）：电商评论情感分析与销量预测\n\n'
    '• 不足：多数仅实现单一环节，缺乏全流程整合\n\n'
    '• 空白：苏宁易购数码配件专项研究尚属空白'
)
add_text_box(s, 45, 125, 420, 380, domestic, font_size=13, color=BLACK)

# Right: International
add_rounded_rect(s, 490, 85, 435, 28, TEAL, '国 外 研 究', 13, WHITE, True)
international = (
    '• Amazon/eBay 官方 Open API 结构化数据获取\n\n'
    '• Scrapy 框架构建多品类商品价格监控系统\n\n'
    '• Playwright / Selenium 浏览器自动化补充采集\n\n'
    '• 优势：官方API数据质量高、稳定性强\n\n'
    '• 趋势：浏览器指纹伪装与反检测研究深入'
)
add_text_box(s, 500, 125, 420, 380, international, font_size=13, color=BLACK)

# Divider
add_shape(s, C.msoShapeRectangle, 478, 90, 3, 400)
set_fill(s.Shapes(s.Shapes.Count), 0xD1D5DB)

page_number(s, 4)

# ================================================================
# SLIDE 5 — ARCHITECTURE
# ================================================================
s = add_slide()
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 540)
set_fill(s.Shapes(1), WHITE)
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 6)
set_fill(s.Shapes(s.Shapes.Count), BLUE)
add_text_box(s, 40, 15, 500, 45, '系统总体架构', font_size=24, color=BLUE, bold=True)
add_text_box(s, 40, 55, 500, 25, 'SYSTEM ARCHITECTURE', font_size=11, color=GRAY)

layers = [
    ('应用调用层', 'main.py 统一入口  --crawl / --analyze / --all 参数控制', BLUE),
    ('数据采集层', 'Requests + BeautifulSoup  商品列表·详情页·翻页爬取', TEAL),
    ('数据清洗层', 'Pandas 流水线  缺失值填充·异常过滤·类型转换·标准化', TEAL),
    ('数据分析层', 'NumPy + Pandas  描述统计·价格区间·销量排行·店铺分析', ORANGE),
    ('可视化层', 'Matplotlib  直方图·柱状图·散点图·饼图  DPI=150', 0x8B5CF6),
]
for i, (name, desc, color) in enumerate(layers):
    y = 85 + i * 85
    add_rounded_rect(s, 45, y, 870, 70, color)
    add_text_box(s, 55, y+5, 200, 30, name, font_size=16, color=WHITE, bold=True)
    add_text_box(s, 55, y+37, 845, 25, desc, font_size=12, color=WHITE)
    if i < len(layers) - 1:
        add_text_box(s, 460, y+70, 40, 18, '▼', font_size=12, color=WHITE, align=C.ppAlignCenter)

# Bottom note
add_text_box(s, 40, 508, 880, 25, 
    '数据流：苏宁页面 → 原始CSV → 清洗CSV/XLSX → 统计TXT → 图表PNG',
    font_size=10, color=GRAY, align=C.ppAlignCenter)

page_number(s, 5)

# ================================================================
# SLIDE 6 — CRAWLER FLOW
# ================================================================
s = add_slide()
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 540)
set_fill(s.Shapes(1), LIGHT_BG)
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 6)
set_fill(s.Shapes(s.Shapes.Count), BLUE)
add_text_box(s, 40, 15, 500, 45, '数据采集流程', font_size=24, color=BLUE, bold=True)

flow = [('1', '构造URL\n请求头', BLUE), ('2', '发送GET\n请求', TEAL), ('3', 'BS4\n解析DOM', TEAL),
        ('4', 'CSS选择器\n定位节点', ORANGE), ('5', '提取字段\n去噪', ORANGE), ('6', '翻页\n判断', 0x8B5CF6), ('7', '输出\nCSV/Excel', BLUE)]
for i, (num, label, color) in enumerate(flow):
    x = 20 + i * 135
    add_rounded_rect(s, x, 110, 115, 110, color)
    add_text_box(s, x, 115, 115, 30, num, font_size=22, color=WHITE, bold=True, align=C.ppAlignCenter)
    add_text_box(s, x, 150, 115, 50, label, font_size=11, color=WHITE, align=C.ppAlignCenter)
    if i < len(flow) - 1:
        add_text_box(s, x+115, 140, 20, 30, '▸', font_size=18, color=GRAY, align=C.ppAlignCenter)

# Anti-crawl section
add_shape(s, C.msoShapeRectangle, 20, 260, 920, 2)
set_fill(s.Shapes(s.Shapes.Count), 0xD1D5DB)
add_text_box(s, 25, 280, 200, 30, '反爬策略', font_size=16, color=BLUE, bold=True)

anti = [('random.uniform(2,4)', '请求间隔随机延时', BLUE), ('User-Agent 伪装', '模拟Chrome浏览器', TEAL),
        ('Session()', 'Cookie 保持连续性', ORANGE), ('timeout=10 重试3次', '超时自动重试', 0x8B5CF6)]
for j, (code, desc, color) in enumerate(anti):
    x = 25 + j * 230
    add_rounded_rect(s, x, 320, 210, 80, WHITE)
    add_text_box(s, x+5, 325, 200, 25, code, font_size=13, color=color, bold=True, align=C.ppAlignCenter)
    add_text_box(s, x+5, 355, 200, 25, desc, font_size=11, color=BLACK, align=C.ppAlignCenter)

# Fields
add_text_box(s, 25, 430, 200, 25, '采集字段', font_size=14, color=ORANGE, bold=True)
fields = ['商品名称', '售价', '月销量', '评价数', '店铺名称', '采集时间']
for j, f in enumerate(fields):
    x = 25 + j * 150
    add_rounded_rect(s, x, 460, 135, 30, ORANGE, f, 10, WHITE, False)

page_number(s, 6)

# ================================================================
# SLIDE 7 — CLEANING
# ================================================================
s = add_slide()
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 540)
set_fill(s.Shapes(1), LIGHT_BG)
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 6)
set_fill(s.Shapes(s.Shapes.Count), BLUE)
add_text_box(s, 40, 15, 600, 45, '数据清洗与预处理', font_size=24, color=BLUE, bold=True)
add_text_box(s, 40, 55, 500, 25, 'DATA CLEANING PIPELINE', font_size=11, color=GRAY)

steps = [
    ('① 缺失值处理', '销量/评价→补0\n店铺→"未知店铺"\n名称/价格缺失→删行', BLUE),
    ('② 价格清洗', '正则去除¥符号\n去除逗号空格\nstr → float', TEAL),
    ('③ 数值解析', '识别"万"×10000\n去除"+"后缀\nstr → int', ORANGE),
    ('④ 异常过滤', '价格≤0 → 删除\n超高值 → 过滤\n类型校验', 0x8B5CF6),
    ('⑤ 文本标准化', '去除多余空白\n清理HTML实体\nUTF-8统一编码', TEAL),
]
for i, (title, desc, color) in enumerate(steps):
    x = 20 + i * 188
    add_rounded_rect(s, x, 100, 170, 140, color)
    add_text_box(s, x+5, 105, 160, 30, title, font_size=13, color=WHITE, bold=True, align=C.ppAlignCenter)
    add_text_box(s, x+5, 140, 160, 85, desc, font_size=10, color=WHITE, align=C.ppAlignCenter)
    if i < len(steps) - 1:
        add_text_box(s, x+170, 145, 18, 30, '→', font_size=18, color=GRAY, align=C.ppAlignCenter)

# Result cards
results = [('526条', '原始记录', BLUE), ('506条', '清洗后保留', TEAL), ('96.2%', '有效保留率', ORANGE),
           ('130条', '缺失值填充', 0x8B5CF6), ('20条', '异常过滤', 0xEF4444)]
for i, (big, label, color) in enumerate(results):
    x = 20 + i * 188
    add_rounded_rect(s, x, 280, 170, 90, WHITE)
    add_text_box(s, x, 285, 170, 45, big, font_size=26, color=color, bold=True, align=C.ppAlignCenter)
    add_text_box(s, x, 330, 170, 25, label, font_size=11, color=GRAY, align=C.ppAlignCenter)

# Additional info
add_text_box(s, 25, 400, 900, 100, 
    '清洗效果：原始526条 → 有效506条（保留率96.2%）  |  缺失值填充130条  |  异常值过滤20条  |  '
    '价格均值¥68.42  |  中位数¥39.90  |  最高¥1,299  |  最低¥5.90',
    font_size=12, color=BLACK)

page_number(s, 7)

# ================================================================
# SLIDE 8 — ANALYSIS + VIZ
# ================================================================
s = add_slide()
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 540)
set_fill(s.Shapes(1), WHITE)
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 6)
set_fill(s.Shapes(s.Shapes.Count), BLUE)
add_text_box(s, 40, 15, 600, 45, '统计分析与可视化', font_size=24, color=BLUE, bold=True)

# Left: Analysis
add_rounded_rect(s, 20, 75, 450, 28, BLUE, '  多维度统计分析', 14, WHITE, True, C.ppAlignLeft)
analysis = (
    '  描述性统计：均值、中位数、标准差、四分位数\n\n'
    '  价格区间分布：5个区间，56.3%集中在0-50元\n\n'
    '  销量 Top-N 排行：头部集中度分析\n\n'
    '  店铺维度：87家店铺，前5家占38%商品\n\n'
    '  价格-销量相关性：Pearson r = -0.437 (p<0.01)\n\n'
    '  分析结果输出为结构化文本报告（TXT）'
)
add_text_box(s, 25, 115, 440, 380, analysis, font_size=13, color=BLACK)

# Right: Visualization
add_rounded_rect(s, 490, 75, 450, 28, ORANGE, '  可视化图表输出', 14, WHITE, True, C.ppAlignLeft)
viz = (
    '  价格分布直方图（bins=30 + KDE密度曲线）\n\n'
    '  销量 Top-10 柱状图（渐变配色 + 数值标签）\n\n'
    '  价格-销量散点图（颜色映射 + 线性趋势线）\n\n'
    '  店铺商品数量饼图（突出头部集中度）\n\n'
    '  输出格式：PNG，DPI=150，尺寸10×6 inch\n\n'
    '  图表可直接用于论文插图与PPT展示'
)
add_text_box(s, 495, 115, 440, 380, viz, font_size=13, color=BLACK)

# Divider
add_shape(s, C.msoShapeRectangle, 476, 80, 3, 410)
set_fill(s.Shapes(s.Shapes.Count), 0xD1D5DB)

page_number(s, 8)

# ================================================================
# SLIDE 9 — RESULTS
# ================================================================
s = add_slide()
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 540)
set_fill(s.Shapes(1), LIGHT_BG)
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 6)
set_fill(s.Shapes(s.Shapes.Count), BLUE)
add_text_box(s, 40, 15, 500, 45, '实验数据结果', font_size=24, color=BLUE, bold=True)

top_stats = [('526', '原始采集记录\n15页列表页', BLUE), ('506', '有效商品记录\n96.2%保留率', TEAL),
             ('237s', '总采集耗时\n~15.8s/页', ORANGE), ('0 次', '反爬触发\n运行全程稳定', 0x8B5CF6)]
for i, (big, label, color) in enumerate(top_stats):
    x = 25 + i * 230
    add_rounded_rect(s, x, 75, 210, 115, color)
    add_text_box(s, x, 80, 210, 50, big, font_size=32, color=WHITE, bold=True, align=C.ppAlignCenter)
    add_text_box(s, x, 132, 210, 45, label, font_size=11, color=WHITE, align=C.ppAlignCenter)

# Findings
findings = [
    ('价格分布', '右偏长尾：56.3%商品在0-50元，均值¥68.42，中位数¥39.90', BLUE),
    ('热销特征', 'Type-C数据线月销10万+，销量Top-10占总销量42%', TEAL),
    ('相关性', '价格与销量 Pearson r = -0.437（p<0.01），中等负相关', ORANGE),
    ('市场格局', '头部集中：Top-5店铺占38%商品，苏宁自营旗舰店占15%+', 0x8B5CF6),
]
for i, (label, desc, color) in enumerate(findings):
    x = 25 + (i % 2) * 465
    y = 220 + (i // 2) * 140
    add_rounded_rect(s, x, y, 445, 115, WHITE)
    add_rounded_rect(s, x+10, y+8, 150, 30, color, label, 13, WHITE, True)
    add_text_box(s, x+170, y+10, 260, 80, desc, font_size=12, color=BLACK)

page_number(s, 9)

# ================================================================
# SLIDE 10 — TECH STACK
# ================================================================
s = add_slide()
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 540)
set_fill(s.Shapes(1), LIGHT_BG)
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 6)
set_fill(s.Shapes(s.Shapes.Count), BLUE)
add_text_box(s, 40, 15, 500, 45, '技术栈与数据字段', font_size=24, color=BLUE, bold=True)

techs = [
    ('Requests', 'HTTP请求\nSession保持\n超时重试', BLUE),
    ('BeautifulSoup', 'HTML解析\nCSS选择器\nlxml引擎', TEAL),
    ('Pandas', '数据清洗\nDataFrame\n统计分析', ORANGE),
    ('Matplotlib', '可视化图表\n直方图/柱状\n散点图/饼图', 0x8B5CF6),
    ('NumPy', '数值计算\n统计函数\n数组操作', 0xEF4444),
]
for i, (name, desc, color) in enumerate(techs):
    x = 20 + i * 188
    add_rounded_rect(s, x, 80, 170, 120, color)
    add_text_box(s, x, 85, 170, 35, name, font_size=17, color=WHITE, bold=True, align=C.ppAlignCenter)
    add_text_box(s, x, 125, 170, 60, desc, font_size=11, color=WHITE, align=C.ppAlignCenter)

# Field table
add_text_box(s, 25, 225, 300, 25, '数据字段设计', font_size=14, color=ORANGE, bold=True)

headers = ['字段名', '类型', '说明', '示例值']
rows = [
    ['product_name', 'str', '商品名称', 'Type-C数据线快充'],
    ['price', 'str', '商品售价', '¥29.90'],
    ['monthly_sales', 'str', '月销量', '1.2万+'],
    ['review_count', 'str', '累计评价数', '5000+'],
    ['shop_name', 'str', '店铺名称', 'XX数码旗舰店'],
]
# Header
for j, h in enumerate(headers):
    x = 40 + j * 220
    add_rounded_rect(s, x, 260, 200, 30, BLUE, h, 11, WHITE, True)
# Data rows
for i, row in enumerate(rows):
    for j, val in enumerate(row):
        x = 40 + j * 220
        y = 295 + i * 32
        bg = WHITE if i % 2 == 0 else 0xEFF6FF
        add_rounded_rect(s, x, y, 200, 28, bg, val, 9, BLACK)

page_number(s, 10)

# ================================================================
# SLIDE 11 — FEATURES
# ================================================================
s = add_slide()
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 540)
set_fill(s.Shapes(1), WHITE)
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 6)
set_fill(s.Shapes(s.Shapes.Count), BLUE)
add_text_box(s, 40, 15, 600, 45, '系统特点与创新点', font_size=24, color=BLUE, bold=True)
add_text_box(s, 40, 55, 400, 25, 'KEY FEATURES', font_size=11, color=GRAY)

features = [
    ('全流程整合', '采集→清洗→分析→可视化\n一站式自动化流水线', BLUE),
    ('模块化设计', '各模块独立封装，文件系统\n松耦合协作，可单独调用', TEAL),
    ('反爬策略', '延时伪装+Session+UA\n超时重试四重保障', ORANGE),
    ('多维分析', '5维度统计分析\n价格·销量·店铺全覆盖', 0x8B5CF6),
    ('自动绘图', '4类图表 DPI=150 高清输出\n可直接用于学术论文', 0xEF4444),
    ('易扩展', '命令行参数控制运行\n预留数据库与异步接口', BLUE),
]
for i, (title, desc, color) in enumerate(features):
    col = i % 3; row = i // 3
    x = 25 + col * 310; y = 95 + row * 205
    add_rounded_rect(s, x, y, 290, 180, color)
    add_text_box(s, x, y+15, 290, 40, title, font_size=18, color=WHITE, bold=True, align=C.ppAlignCenter)
    add_text_box(s, x, y+65, 290, 90, desc, font_size=13, color=WHITE, align=C.ppAlignCenter)

page_number(s, 11)

# ================================================================
# SLIDE 12 — LIMITATIONS & FUTURE
# ================================================================
s = add_slide()
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 540)
set_fill(s.Shapes(1), LIGHT_BG)
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 6)
set_fill(s.Shapes(s.Shapes.Count), BLUE)
add_text_box(s, 40, 15, 600, 45, '局限性与未来展望', font_size=24, color=BLUE, bold=True)
add_text_box(s, 40, 55, 400, 25, 'LIMITATIONS & FUTURE WORK', font_size=11, color=GRAY)

# Left: Limitations (red)
add_rounded_rect(s, 25, 95, 445, 400, WHITE)
add_rounded_rect(s, 25, 95, 445, 32, 0xEF4444, '  当前局限性', 14, WHITE, True, C.ppAlignLeft)
limitations = (
    '  单线程同步爬取，大规模采集任务效率不足\n\n'
    '  未集成IP代理池，长期运行存在IP封禁风险\n\n'
    '  仅支持CSV/Excel文件存储，缺乏数据库方案\n\n'
    '  未涉及评论情感分析、ML销量预测等深度挖掘\n\n'
    '  静态图片输出，缺乏交互式数据看板'
)
add_text_box(s, 30, 140, 430, 340, limitations, font_size=13, color=BLACK)

# Right: Future (teal)
add_rounded_rect(s, 490, 95, 445, 400, WHITE)
add_rounded_rect(s, 490, 95, 445, 32, TEAL, '  未来改进方向', 14, WHITE, True, C.ppAlignLeft)
future = (
    '  引入 aiohttp + asyncio 异步框架，效率提升5-10倍\n\n'
    '  集成代理池 + 自适应频率调节，支持无人值守运行\n\n'
    '  接入 MySQL/MongoDB 建立商品历史价格数据库\n\n'
    '  拓展 jieba 分词 + SnowNLP 情感分析 + ML预测\n\n'
    '  开发 Streamlit 交互式数据分析 Web 应用'
)
add_text_box(s, 495, 140, 430, 340, future, font_size=13, color=BLACK)

page_number(s, 12)

# ================================================================
# SLIDE 13 — THANK YOU
# ================================================================
s = add_slide()
add_shape(s, C.msoShapeRectangle, 0, 0, 960, 540)
set_fill(s.Shapes(1), DARK_BG)
add_shape(s, C.msoShapeRectangle, 0, 470, 960, 70)
set_fill(s.Shapes(s.Shapes.Count), BLUE)

add_circle(s, 700, 20, 200, 0x1E293F)
add_circle(s, 820, 180, 110, 0x253350)

add_text_box(s, 0, 130, 960, 120, '谢谢！', font_size=56, color=WHITE, bold=True, align=C.ppAlignCenter)
add_text_box(s, 0, 240, 960, 50, 'THANK YOU', font_size=22, color=TEAL, align=C.ppAlignCenter)
add_shape(s, C.msoShapeRectangle, 400, 305, 160, 3)
set_fill(s.Shapes(s.Shapes.Count), ORANGE)

add_text_box(s, 0, 335, 960, 30, '基于Python爬虫的电商商品数据采集与分析研究 —— 以苏宁易购数码配件为例', 
            font_size=12, color=GRAY, align=C.ppAlignCenter)
add_text_box(s, 0, 370, 960, 25, '答辩人：雷博闻', font_size=14, color=WHITE, align=C.ppAlignCenter)
add_text_box(s, 0, 395, 960, 25, '《数据采集与处理》课程项目  |  2026年7月', font_size=11, color=GRAY, align=C.ppAlignCenter)

page_number(s, 13)

# ================================================================
# SAVE & CLOSE
# ================================================================
pres.SaveAs(OUTPUT)
pres.Close()
ppt.Quit()
print(f'OK: {OUTPUT}')
print('Slides: 13')
