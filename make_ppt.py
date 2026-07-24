#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成论文答辩PPT - 全新重写版"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt, Cm, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

OUTPUT = os.path.join(
    r'C:\Users\suandetian\.openclaw\workspace\paper_output\suning_paper',
    '电商数据采集与分析_答辩PPT_雷博闻.pptx'
)

prs = Presentation()
prs.slide_width  = Inches(13.333)
prs.slide_height = Inches(7.5)
SW = prs.slide_width
SH = prs.slide_height

# ── Colors ──
NAVY   = RGBColor(0x0F, 0x17, 0x2A)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
BLUE   = RGBColor(0x3B, 0x82, 0xF6)
TEAL   = RGBColor(0x14, 0xB8, 0xA6)
AMBER  = RGBColor(0xF5, 0x9E, 0x0B)
RED    = RGBColor(0xEF, 0x44, 0x44)
PURPLE = RGBColor(0x8B, 0x5C, 0xF6)
DARK   = RGBColor(0x1E, 0x29, 0x3F)
GRAY   = RGBColor(0x9C, 0xA3, 0xAF)
LIGHT  = RGBColor(0xF3, 0xF4, 0xF6)
BORDER = RGBColor(0xE5, 0xE7, 0xEB)

TOTAL = 13

# ── Helpers ──
def blank_slide():
    return prs.slides.add_slide(prs.slide_layouts[6])

def bg(slide, color):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color

def rrect(slide, l, t, w, h, fill, text='', fs=14, tc=WHITE, bold=False, align=PP_ALIGN.CENTER):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h)
    s.fill.solid(); s.fill.fore_color.rgb = fill; s.line.fill.background()
    if text:
        tf = s.text_frame; tf.word_wrap = True
        tf.paragraphs[0].text = text
        tf.paragraphs[0].font.size = Pt(fs)
        tf.paragraphs[0].font.color.rgb = tc
        tf.paragraphs[0].font.bold = bold
        tf.paragraphs[0].font.name = 'Microsoft YaHei'
        tf.paragraphs[0].alignment = align
    return s

def rect(slide, l, t, w, h, fill):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
    s.fill.solid(); s.fill.fore_color.rgb = fill; s.line.fill.background()
    return s

def oval(slide, l, t, w, h, fill, text='', fs=12, tc=WHITE):
    s = slide.shapes.add_shape(MSO_SHAPE.OVAL, l, t, w, h)
    s.fill.solid(); s.fill.fore_color.rgb = fill; s.line.fill.background()
    if text:
        tf = s.text_frame; tf.word_wrap = True
        tf.paragraphs[0].text = text
        tf.paragraphs[0].font.size = Pt(fs)
        tf.paragraphs[0].font.color.rgb = tc
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.name = 'Microsoft YaHei'
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    return s

def tb(slide, l, t, w, h, text, fs=14, color=DARK, bold=False, align=PP_ALIGN.LEFT, font='Microsoft YaHei'):
    box = slide.shapes.add_textbox(l, t, w, h)
    tf = box.text_frame; tf.word_wrap = True
    tf.paragraphs[0].text = text
    tf.paragraphs[0].font.size = Pt(fs)
    tf.paragraphs[0].font.color.rgb = color
    tf.paragraphs[0].font.bold = bold
    tf.paragraphs[0].font.name = font
    tf.paragraphs[0].alignment = align
    return tf

def bullets(slide, l, t, w, h, items, fs=14, color=DARK):
    box = slide.shapes.add_textbox(l, t, w, h)
    tf = box.text_frame; tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.font.size = Pt(fs)
        p.font.color.rgb = color
        p.font.name = 'Microsoft YaHei'
        p.space_after = Pt(8)
    return tf

def top_bar(slide):
    rect(slide, Cm(0), Cm(0), SW, Cm(0.08), BLUE)

def page_num(slide, n):
    tb(slide, Cm(12.0), Cm(7.0), Cm(1.2), Cm(0.4), f'{n} / {TOTAL}', fs=9, color=GRAY, align=PP_ALIGN.RIGHT)

# ═══════════════════════════════════════════
# SLIDE 1: COVER (dark)
# ═══════════════════════════════════════════
s = blank_slide(); bg(s, NAVY)
rect(s, Cm(0), Cm(6.5), SW, Cm(1.0), BLUE)

# Decorative circles
oval(s, Cm(9.5), Cm(0.8), Cm(2.8), Cm(2.8), RGBColor(0x1E, 0x29, 0x3F))
oval(s, Cm(11.2), Cm(3.2), Cm(1.6), Cm(1.6), RGBColor(0x25, 0x33, 0x50))

tb(s, Cm(1.5), Cm(1.8), Cm(10), Cm(1.8), '基于Python爬虫的电商商品\n数据采集与分析研究', fs=38, color=WHITE, bold=True)
tb(s, Cm(1.5), Cm(3.8), Cm(8), Cm(0.7), '—— 以苏宁易购数码配件为例', fs=18, color=TEAL)
rect(s, Cm(1.5), Cm(4.7), Cm(2.5), Cm(0.04), AMBER)
tb(s, Cm(1.5), Cm(5.1), Cm(6), Cm(0.5), '答辩人：雷博闻', fs=15, color=WHITE)
tb(s, Cm(1.5), Cm(5.5), Cm(6), Cm(0.4), '《数据采集与处理》课程项目答辩', fs=12, color=GRAY)
tb(s, Cm(1.5), Cm(5.9), Cm(6), Cm(0.4), '2026年7月', fs=12, color=GRAY)
page_num(s, 1)

# ═══════════════════════════════════════════
# SLIDE 2: OUTLINE
# ═══════════════════════════════════════════
s = blank_slide(); bg(s, LIGHT); top_bar(s)
tb(s, Cm(1.2), Cm(0.3), Cm(5), Cm(0.8), '汇报提纲', fs=28, color=BLUE, bold=True)
tb(s, Cm(1.2), Cm(0.95), Cm(5), Cm(0.4), 'OUTLINE', fs=11, color=GRAY)

items = [
    ('01', '研究背景与意义', '电商数据价值与行业痛点'),
    ('02', '国内外研究现状', '国内外技术方案对比分析'),
    ('03', '系统总体架构', '五层模块化架构设计'),
    ('04', '核心模块实现', '采集·清洗·分析·可视化'),
    ('05', '实验结果与分析', '526条商品数据多维度分析'),
    ('06', '总结与展望', '不足与未来改进方向'),
]
for i, (num, title, desc) in enumerate(items):
    y = Cm(1.8) + i * Cm(0.88)
    oval(s, Cm(1.8), y, Cm(0.65), Cm(0.65), BLUE if i < 5 else TEAL, num, 12, WHITE)
    tb(s, Cm(2.8), y + Cm(0.02), Cm(8), Cm(0.35), title, fs=18, color=DARK, bold=True)
    tb(s, Cm(2.8), y + Cm(0.4), Cm(8), Cm(0.28), desc, fs=11, color=GRAY)
page_num(s, 2)

# ═══════════════════════════════════════════
# SLIDE 3: BACKGROUND
# ═══════════════════════════════════════════
s = blank_slide(); bg(s, LIGHT); top_bar(s)
tb(s, Cm(1.2), Cm(0.3), Cm(8), Cm(0.8), '研究背景与意义', fs=28, color=BLUE, bold=True)

bullets(s, Cm(1.2), Cm(1.5), Cm(7.5), Cm(5.5), [
    '中国网络购物用户突破 10 亿，电商平台汇聚海量多维商品数据',
    '数码配件品类：产品迭代快、品牌众多、价格波动频繁',
    '传统人工采集方式效率低，难以满足实时多维度分析需求',
    'Python 爬虫+数据分析生态（Requests / BS4 / Pandas / Matplotlib）成熟',
    '研究目标：构建"采集→清洗→分析→可视化"全流程自动化系统',
    '实际应用：市场调研、竞品分析、选品决策、价格监控',
], fs=16, color=DARK)

# Right side stat blocks
for i, (big, sub, clr) in enumerate([
    ('10亿+', '网购用户规模', BLUE),
    ('526条', '采集商品记录', TEAL),
    ('96.2%', '数据有效保留率', AMBER),
]):
    y = Cm(1.5) + i * Cm(1.85)
    rrect(s, Cm(9.2), y, Cm(3.2), Cm(1.55), clr)
    tb(s, Cm(9.2), y + Cm(0.25), Cm(3.2), Cm(0.7), big, fs=32, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    tb(s, Cm(9.2), y + Cm(0.95), Cm(3.2), Cm(0.4), sub, fs=13, color=WHITE, align=PP_ALIGN.CENTER)
page_num(s, 3)

# ═══════════════════════════════════════════
# SLIDE 4: RESEARCH STATUS
# ═══════════════════════════════════════════
s = blank_slide(); bg(s, LIGHT); top_bar(s)
tb(s, Cm(1.2), Cm(0.3), Cm(8), Cm(0.8), '国内外研究现状', fs=28, color=BLUE, bold=True)

# Left panel
rect(s, Cm(1.0), Cm(1.5), Cm(5.5), Cm(5.5), WHITE)
rrect(s, Cm(1.0), Cm(1.5), Cm(5.5), Cm(0.6), BLUE, '  国 内 研 究', 14, WHITE, True, PP_ALIGN.LEFT)
bullets(s, Cm(1.3), Cm(2.4), Cm(5.0), Cm(4.3), [
    '陈明等（2022）：Selenium + 京东商品采集',
    '王丽华等（2023）：Scrapy-Redis 分布式架构',
    '刘洋等（2022）：评论情感分析与销量预测',
    '',
    '不足：多数研究仅实现单一环节',
    '不足：缺少全流程系统整合案例',
    '空白：苏宁数码配件专项研究缺失',
], fs=13, color=DARK)

# Right panel
rect(s, Cm(6.8), Cm(1.5), Cm(5.5), Cm(5.5), WHITE)
rrect(s, Cm(6.8), Cm(1.5), Cm(5.5), Cm(0.6), TEAL, '  国 外 研 究', 14, WHITE, True, PP_ALIGN.LEFT)
bullets(s, Cm(7.1), Cm(2.4), Cm(5.0), Cm(4.3), [
    'Amazon / eBay 官方 Open API 数据',
    'Scrapy 框架 + 多品类价格监控系统',
    'Playwright / Selenium 浏览器自动化',
    '',
    '优势：官方 API 数据质量高、稳定',
    '趋势：浏览器指纹伪装研究深入',
    '局限：封闭平台仍需 Web Scraping',
], fs=13, color=DARK)
page_num(s, 4)

# ═══════════════════════════════════════════
# SLIDE 5: ARCHITECTURE
# ═══════════════════════════════════════════
s = blank_slide(); bg(s, WHITE); top_bar(s)
tb(s, Cm(1.2), Cm(0.3), Cm(8), Cm(0.8), '系统总体架构', fs=28, color=BLUE, bold=True)
tb(s, Cm(1.2), Cm(0.95), Cm(8), Cm(0.4), '模块化五层设计 · 文件系统松耦合协作', fs=12, color=GRAY)

layers = [
    ('应用调用层', 'main.py 统一入口  —crawl / —analyze / —all', BLUE),
    ('数据采集层', 'Requests + BeautifulSoup  商品列表 · 详情页 · 翻页爬取', TEAL),
    ('数据清洗层', 'Pandas 流水线  缺失值填充 · 异常过滤 · 类型转换 · 标准化', TEAL),
    ('数据分析层', 'NumPy + Pandas  描述统计 · 价格区间 · 销量排行 · 店铺分析', AMBER),
    ('可视化层', 'Matplotlib  直方图 · 柱状图 · 散点图 · 饼图  DPI=150', PURPLE),
]
for i, (name, desc, clr) in enumerate(layers):
    y = Cm(1.8) + i * Cm(1.05)
    rrect(s, Cm(1.2), y, Cm(11), Cm(0.85), clr)
    tb(s, Cm(1.5), y + Cm(0.08), Cm(2.8), Cm(0.3), name, fs=16, color=WHITE, bold=True)
    tb(s, Cm(4.5), y + Cm(0.08), Cm(7.5), Cm(0.7), desc, fs=12, color=WHITE)

tb(s, Cm(1.2), Cm(7.0), Cm(11), Cm(0.4), 
   '数据流：苏宁页面 → 原始 CSV → 清洗 CSV/XLSX → 统计报告 TXT → 可视化图表 PNG',
   fs=10, color=GRAY, align=PP_ALIGN.CENTER)
page_num(s, 5)

# ═══════════════════════════════════════════
# SLIDE 6: CRAWLER FLOW
# ═══════════════════════════════════════════
s = blank_slide(); bg(s, LIGHT); top_bar(s)
tb(s, Cm(1.2), Cm(0.3), Cm(8), Cm(0.8), '数据采集流程', fs=28, color=BLUE, bold=True)

flow = ['构造URL\n请求头', '发送GET\n请求', 'BS4\n解析DOM', 'CSS选择器\n定位节点', '提取字段\n去噪', '翻页\n判断', '输出\nCSV/Excel']
for i, label in enumerate(flow):
    x = Cm(0.6) + i * Cm(1.8)
    clr = [BLUE, TEAL, TEAL, AMBER, AMBER, PURPLE, BLUE][i]
    rrect(s, x, Cm(1.5), Cm(1.55), Cm(2.0), clr)
    tb(s, x, Cm(1.55), Cm(1.55), Cm(0.4), str(i+1), fs=22, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    tb(s, x, Cm(2.2), Cm(1.55), Cm(1.1), label, fs=11, color=WHITE, align=PP_ALIGN.CENTER)

# Anti-crawl
rect(s, Cm(0.6), Cm(4.0), Cm(12.2), Cm(0.02), BORDER)
tb(s, Cm(0.6), Cm(4.2), Cm(3), Cm(0.5), '反爬策略', fs=16, color=BLUE, bold=True)

anti = [('random.uniform(2,4)', '请求间隔随机延时', BLUE),
        ('User-Agent 伪装', '模拟 Chrome 浏览器', TEAL),
        ('Session 保持', 'Cookie 连续性', AMBER),
        ('timeout=10', '超时重试 max 3次', PURPLE)]
for j, (code, desc, clr) in enumerate(anti):
    x = Cm(0.6) + j * Cm(3.1)
    rrect(s, x, Cm(4.8), Cm(2.8), Cm(1.1), WHITE)
    tb(s, x, Cm(4.9), Cm(2.8), Cm(0.5), code, fs=13, color=clr, bold=True, align=PP_ALIGN.CENTER)
    tb(s, x, Cm(5.4), Cm(2.8), Cm(0.4), desc, fs=11, color=DARK, align=PP_ALIGN.CENTER)

# Fields
tb(s, Cm(0.6), Cm(6.2), Cm(3), Cm(0.4), '采集字段', fs=14, color=AMBER, bold=True)
for j, f in enumerate(['商品名称', '售价', '月销量', '评价数', '店铺名称', '采集时间']):
    x = Cm(0.6) + j * Cm(2.05)
    rrect(s, x, Cm(6.7), Cm(1.85), Cm(0.45), AMBER, f, 10, WHITE)
page_num(s, 6)

# ═══════════════════════════════════════════
# SLIDE 7: CLEANING
# ═══════════════════════════════════════════
s = blank_slide(); bg(s, LIGHT); top_bar(s)
tb(s, Cm(1.2), Cm(0.3), Cm(8), Cm(0.8), '数据清洗与预处理', fs=28, color=BLUE, bold=True)

steps = [
    ('① 缺失值处理', '销量/评价→补0\n店铺→未知店铺\n名称/价格空→刪行', BLUE),
    ('② 价格清洗', '正则去除¥符号\n去除逗号+空格\nstr → float', TEAL),
    ('③ 数值解析', '识别"万"×10000\n去除"+"后缀\nstr → int', AMBER),
    ('④ 异常过滤', '价格≤0 → 删除\n超高值 → 过滤\n类型校验', PURPLE),
    ('⑤ 文本标准化', '去除多余空白\n清理HTML实体\nUTF-8统一', TEAL),
]
for i, (title, desc, clr) in enumerate(steps):
    x = Cm(0.5) + i * Cm(2.55)
    rrect(s, x, Cm(1.5), Cm(2.3), Cm(2.5), clr)
    tb(s, x, Cm(1.6), Cm(2.3), Cm(0.5), title, fs=14, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    tb(s, x, Cm(2.2), Cm(2.3), Cm(1.6), desc, fs=11, color=WHITE, align=PP_ALIGN.CENTER)

# Result cards
results = [('526条', '原始记录', BLUE), ('506条', '清洗保留', TEAL), ('96.2%', '有效保留率', AMBER),
           ('130条', '缺失填充', PURPLE), ('20条', '异常过滤', RED)]
for i, (big, sub, clr) in enumerate(results):
    x = Cm(0.5) + i * Cm(2.55)
    rrect(s, x, Cm(4.3), Cm(2.3), Cm(1.3), WHITE)
    tb(s, x, Cm(4.4), Cm(2.3), Cm(0.7), big, fs=28, color=clr, bold=True, align=PP_ALIGN.CENTER)
    tb(s, x, Cm(5.1), Cm(2.3), Cm(0.4), sub, fs=12, color=GRAY, align=PP_ALIGN.CENTER)

tb(s, Cm(0.5), Cm(6.0), Cm(12.3), Cm(1.2),
   '价格统计：均值¥68.42 | 中位数¥39.90 | 最小值¥5.90 | 最大值¥1,299 | 标准差127.35\n'
   '月销量统计：均值3,847 | 中位数520 | 25%分位48 | 75%分位2,800 | 最高100,000+',
   fs=13, color=DARK)
page_num(s, 7)

# ═══════════════════════════════════════════
# SLIDE 8: ANALYSIS & VIZ
# ═══════════════════════════════════════════
s = blank_slide(); bg(s, WHITE); top_bar(s)
tb(s, Cm(1.2), Cm(0.3), Cm(8), Cm(0.8), '统计分析与可视化', fs=28, color=BLUE, bold=True)

# Left
rrect(s, Cm(0.8), Cm(1.5), Cm(5.8), Cm(0.5), BLUE, '  多维度统计分析', 15, WHITE, True, PP_ALIGN.LEFT)
bullets(s, Cm(1.0), Cm(2.3), Cm(5.4), Cm(4.8), [
    '描述性统计：均值、中位数、标准差、四分位数',
    '价格区间分布：5区间，56.3%商品 0-50元',
    '销量 Top-N 排行：头部商品集中度分析',
    '店铺维度：87家店铺，前5占38%商品',
    '价格-销量相关性：Pearson r = -0.437',
    '输出：结构化统计报告（TXT文本格式）',
], fs=14, color=DARK)

# Right
rrect(s, Cm(7.0), Cm(1.5), Cm(5.5), Cm(0.5), AMBER, '  可视化图表输出', 15, WHITE, True, PP_ALIGN.LEFT)
bullets(s, Cm(7.2), Cm(2.3), Cm(5.1), Cm(4.8), [
    '价格分布直方图（bins=30 + KDE 密度曲线）',
    '销量 Top-10 柱状图（渐变配色 + 数值标签）',
    '价格-销量散点图（颜色映射 + 趋势线）',
    '店铺商品数量占比饼图',
    '输出：PNG / DPI=150 / 10×6 inch',
    '图表可直接用于论文插图和PPT展示',
], fs=14, color=DARK)
page_num(s, 8)

# ═══════════════════════════════════════════
# SLIDE 9: RESULTS
# ═══════════════════════════════════════════
s = blank_slide(); bg(s, LIGHT); top_bar(s)
tb(s, Cm(1.2), Cm(0.3), Cm(8), Cm(0.8), '实验数据结果', fs=28, color=BLUE, bold=True)

# Top cards
top = [('526', '原始采集\n15页列表页', BLUE), ('506', '有效记录\n96.2%保留率', TEAL),
       ('237s', '总耗时\n~15.8s/页', AMBER), ('0 次', '反爬触发\n全程稳定', PURPLE)]
for i, (big, sub, clr) in enumerate(top):
    x = Cm(0.8) + i * Cm(3.15)
    rrect(s, x, Cm(1.4), Cm(2.9), Cm(1.6), clr)
    tb(s, x, Cm(1.5), Cm(2.9), Cm(0.7), big, fs=34, color=WHITE, bold=True, align=PP_ALIGN.CENTER, font='Consolas')
    tb(s, x, Cm(2.2), Cm(2.9), Cm(0.6), sub, fs=12, color=WHITE, align=PP_ALIGN.CENTER)

# Findings
findings = [
    ('价格分布', '右偏长尾：56.3%商品 0-50元', '均值¥68.42，中位数¥39.90', BLUE),
    ('热销特征', 'Type-C数据线月销10万+', '销量Top-10占总销量42%', TEAL),
    ('相关性', '价格-销量 r = -0.437', 'p<0.01，呈中等程度负相关', AMBER),
    ('市场格局', 'Top-5店铺占38%商品', '苏宁自营旗舰店占15%+', PURPLE),
]
for i, (label, line1, line2, clr) in enumerate(findings):
    x = Cm(0.8) + (i % 2) * Cm(6.3)
    y = Cm(3.4) + (i // 2) * Cm(1.75)
    rect(s, x, y, Cm(6.0), Cm(1.5), WHITE)
    rrect(s, x + Cm(0.2), y + Cm(0.25), Cm(2.0), Cm(0.55), clr, label, 14, WHITE, True)
    tb(s, x + Cm(2.5), y + Cm(0.2), Cm(3.3), Cm(0.45), line1, fs=13, color=DARK, bold=True)
    tb(s, x + Cm(2.5), y + Cm(0.7), Cm(3.3), Cm(0.4), line2, fs=12, color=GRAY)
page_num(s, 9)

# ═══════════════════════════════════════════
# SLIDE 10: TECH STACK
# ═══════════════════════════════════════════
s = blank_slide(); bg(s, LIGHT); top_bar(s)
tb(s, Cm(1.2), Cm(0.3), Cm(8), Cm(0.8), '技术栈与数据字段', fs=28, color=BLUE, bold=True)

# Tech cards
techs = [('Requests', 'HTTP 请求\nSession 管理\n超时重试', BLUE),
         ('BeautifulSoup', 'HTML 解析\nCSS 选择器\nlxml 引擎', TEAL),
         ('Pandas', '数据清洗\nDataFrame\n统计分析', AMBER),
         ('Matplotlib', '图表可视化\n直方图/柱状\n散点图/饼图', PURPLE),
         ('NumPy', '数值计算\n统计函数\n数组操作', RED)]
for i, (name, desc, clr) in enumerate(techs):
    x = Cm(0.5) + i * Cm(2.55)
    rrect(s, x, Cm(1.4), Cm(2.3), Cm(1.8), clr)
    tb(s, x, Cm(1.5), Cm(2.3), Cm(0.5), name, fs=17, color=WHITE, bold=True, align=PP_ALIGN.CENTER, font='Consolas')
    tb(s, x, Cm(2.2), Cm(2.3), Cm(1.0), desc, fs=12, color=WHITE, align=PP_ALIGN.CENTER)

# Field table header
fields_h = ['字段名', '类型', '说明', '示例值']
for j, h in enumerate(fields_h):
    x = Cm(1.3) + j * Cm(2.75)
    rrect(s, x, Cm(3.6), Cm(2.5), Cm(0.5), BLUE, h, 12, WHITE, True)

# Field table rows
rows = [['product_name', 'str', '商品名称', 'Type-C数据线快充'],
        ['price', 'str', '商品售价', '¥29.90'],
        ['monthly_sales', 'str', '月销量', '1.2万+'],
        ['review_count', 'str', '累计评价', '5000+'],
        ['shop_name', 'str', '店铺名称', 'XX数码旗舰店']]
for i, row in enumerate(rows):
    for j, val in enumerate(row):
        x = Cm(1.3) + j * Cm(2.75)
        y = Cm(4.15) + i * Cm(0.48)
        bg_clr = WHITE if i % 2 == 0 else RGBColor(0xEF, 0xF6, 0xFF)
        rrect(s, x, y, Cm(2.5), Cm(0.42), bg_clr, val, 10, DARK)
page_num(s, 10)

# ═══════════════════════════════════════════
# SLIDE 11: FEATURES
# ═══════════════════════════════════════════
s = blank_slide(); bg(s, WHITE); top_bar(s)
tb(s, Cm(1.2), Cm(0.3), Cm(8), Cm(0.8), '系统特点与创新', fs=28, color=BLUE, bold=True)
tb(s, Cm(1.2), Cm(0.95), Cm(8), Cm(0.35), 'KEY FEATURES & INNOVATION', fs=11, color=GRAY)

features = [
    ('全流程整合', '采集→清洗→分析→可视化\n一站式自动化流水线', BLUE),
    ('模块化设计', '各模块独立封装\n文件系统松耦合协作', TEAL),
    ('反爬策略', '延时伪装+Session+UA\n超时重试四重保障', AMBER),
    ('多维分析', '5维度统计分析\n价格·销量·店铺全覆盖', PURPLE),
    ('自动绘图', '4类图表 DPI=150 高清\n可直接用于论文插图', RED),
    ('高可扩展', '命令行参数控制运行\n预留数据库与异步接口', BLUE),
]
for i, (title, desc, clr) in enumerate(features):
    col = i % 3; row = i // 3
    x = Cm(0.8) + col * Cm(4.2)
    y = Cm(1.7) + row * Cm(2.7)
    rrect(s, x, y, Cm(3.85), Cm(2.35), clr)
    tb(s, x, y + Cm(0.2), Cm(3.85), Cm(0.6), title, fs=18, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    tb(s, x, y + Cm(1.0), Cm(3.85), Cm(1.1), desc, fs=13, color=WHITE, align=PP_ALIGN.CENTER)
page_num(s, 11)

# ═══════════════════════════════════════════
# SLIDE 12: LIMITATIONS & FUTURE
# ═══════════════════════════════════════════
s = blank_slide(); bg(s, LIGHT); top_bar(s)
tb(s, Cm(1.2), Cm(0.3), Cm(8), Cm(0.8), '局限性与未来展望', fs=28, color=BLUE, bold=True)

# Left panel
rect(s, Cm(0.8), Cm(1.5), Cm(5.8), Cm(5.3), WHITE)
rrect(s, Cm(0.8), Cm(1.5), Cm(5.8), Cm(0.55), RED, '  当前局限性', 15, WHITE, True, PP_ALIGN.LEFT)
bullets(s, Cm(1.1), Cm(2.4), Cm(5.3), Cm(4.1), [
    '单线程同步架构，大规模任务采集效率不足',
    '未集成IP代理池，长期运行存在封禁风险',
    '仅支持CSV/Excel文件，缺乏数据库持久化',
    '未涉及评论情感分析与ML销量预测模型',
    '静态图片输出，缺少交互式数据看板',
], fs=14, color=DARK)

# Right panel
rect(s, Cm(6.9), Cm(1.5), Cm(5.6), Cm(5.3), WHITE)
rrect(s, Cm(6.9), Cm(1.5), Cm(5.6), Cm(0.55), TEAL, '  未来改进方向', 15, WHITE, True, PP_ALIGN.LEFT)
bullets(s, Cm(7.2), Cm(2.4), Cm(5.1), Cm(4.1), [
    '引入 aiohttp+asyncio 异步框架，效率提升5-10倍',
    '集成代理池+自适应频率，支持无人值守运行',
    '接入 MySQL/MongoDB，建立商品历史价格库',
    '拓展 jieba分词+SnowNLP情感分析+ML预测',
    '开发 Streamlit 交互式数据分析 Web 应用',
], fs=14, color=DARK)
page_num(s, 12)

# ═══════════════════════════════════════════
# SLIDE 13: THANK YOU
# ═══════════════════════════════════════════
s = blank_slide(); bg(s, NAVY)
rect(s, Cm(0), Cm(6.5), SW, Cm(1.0), BLUE)
oval(s, Cm(9.5), Cm(0.8), Cm(2.8), Cm(2.8), RGBColor(0x1E, 0x29, 0x3F))
oval(s, Cm(11.2), Cm(3.2), Cm(1.6), Cm(1.6), RGBColor(0x25, 0x33, 0x50))

tb(s, Cm(0), Cm(1.5), SW, Cm(1.5), '谢谢！', fs=56, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
tb(s, Cm(0), Cm(2.8), SW, Cm(0.6), 'THANK YOU', fs=22, color=TEAL, align=PP_ALIGN.CENTER)
rect(s, Cm(5.5), Cm(3.6), Cm(2.3), Cm(0.04), AMBER)

tb(s, Cm(0), Cm(4.0), SW, Cm(0.5), 
   '基于Python爬虫的电商商品数据采集与分析研究 —— 以苏宁易购数码配件为例',
   fs=12, color=GRAY, align=PP_ALIGN.CENTER)
tb(s, Cm(0), Cm(4.5), SW, Cm(0.4), '答辩人：雷博闻', fs=15, color=WHITE, align=PP_ALIGN.CENTER)
tb(s, Cm(0), Cm(4.9), SW, Cm(0.4), '《数据采集与处理》课程项目  |  2026年7月', fs=11, color=GRAY, align=PP_ALIGN.CENTER)
page_num(s, 13)

# ═══════════════════════════════════════════
prs.save(OUTPUT)
print(f'OK: {OUTPUT}')
print(f'Size: {os.path.getsize(OUTPUT)/1024:.1f} KB')
print(f'Slides: {TOTAL}')
