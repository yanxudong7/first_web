# -*- coding: utf-8 -*-
"""
基于Python爬虫的电商商品数据采集与分析研究 —— PPT生成脚本
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

# ─── 配色方案 ───
DARK_BG = RGBColor(0x1A, 0x1A, 0x2E)       # 深蓝黑
ACCENT = RGBColor(0x00, 0xD2, 0xFF)         # 青蓝
ACCENT2 = RGBColor(0x7B, 0x2F, 0xBE)        # 紫色
ACCENT3 = RGBColor(0xFF, 0x6B, 0x6B)        # 珊瑚红
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY = RGBColor(0xCC, 0xCC, 0xCC)
MID_GRAY = RGBColor(0x99, 0x99, 0x99)
CARD_BG = RGBColor(0x25, 0x25, 0x3A)        # 卡片背景

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# ─── 辅助函数 ───
def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_textbox(slide, left, top, width, height, text, font_size=18, color=WHITE, bold=False, alignment=PP_ALIGN.LEFT, font_name='Microsoft YaHei', anchor=MSO_ANCHOR.TOP):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    txBox.word_wrap = True
    tf = txBox.text_frame
    tf.auto_size = None
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return txBox

def add_para(text_frame, text, font_size=14, color=WHITE, bold=False, alignment=PP_ALIGN.LEFT, space_before=Pt(4), font_name='Microsoft YaHei'):
    p = text_frame.add_paragraph()
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    p.space_before = space_before
    return p

def add_bullet(text_frame, text, font_size=14, color=WHITE, level=0, bold=False, font_name='Microsoft YaHei'):
    p = text_frame.add_paragraph()
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.level = level
    p.space_before = Pt(3)
    return p

def add_accent_line(slide, left, top, width, color=ACCENT):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Pt(3))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape

def add_rounded_card(slide, left, top, width, height, fill_color=CARD_BG):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    return shape

def add_stat_card(slide, left, top, width, height, number, label, num_color=ACCENT):
    """添加统计数字卡片"""
    card = add_rounded_card(slide, left, top, width, height)
    tf = card.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = number
    p.font.size = Pt(36)
    p.font.color.rgb = num_color
    p.font.bold = True
    p.font.name = 'Microsoft YaHei'
    p.alignment = PP_ALIGN.CENTER
    add_para(tf, label, font_size=13, color=LIGHT_GRAY, alignment=PP_ALIGN.CENTER, space_before=Pt(2))
    return card

def add_slide_number(slide, num, total=14):
    add_textbox(slide, 12.2, 7.05, 1, 0.4, f"{num}/{total}", font_size=10, color=MID_GRAY, alignment=PP_ALIGN.RIGHT)

def add_section_header(slide, title, subtitle=""):
    """左侧大标题区域"""
    add_accent_line(slide, 0.6, 1.2, 1.5)
    add_textbox(slide, 0.6, 1.35, 3.5, 0.7, title, font_size=32, color=WHITE, bold=True)
    if subtitle:
        add_textbox(slide, 0.65, 2.1, 4, 0.5, subtitle, font_size=14, color=MID_GRAY)

# ══════════════════════════════════════════
# 第1页：封面
# ══════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
set_slide_bg(slide, DARK_BG)

# 装饰色块
deco1 = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.15), Inches(7.5))
deco1.fill.solid(); deco1.fill.fore_color.rgb = ACCENT; deco1.line.fill.background()

deco2 = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.15), Inches(0), Inches(0.04), Inches(7.5))
deco2.fill.solid(); deco2.fill.fore_color.rgb = RGBColor(0x00, 0x8f, 0xb3); deco2.line.fill.background()

# 顶部装饰弧线
arc_shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(-1.5), Inches(-1.5), Inches(5), Inches(5))
arc_shape.fill.solid()
arc_shape.fill.fore_color.rgb = RGBColor(0x1F, 0x1F, 0x38)
arc_shape.line.fill.background()

# 主标题
add_textbox(slide, 1.5, 1.5, 10.5, 1.2, "基于Python爬虫的电商商品数据采集与分析研究", font_size=40, color=WHITE, bold=True)

# 副标题
add_accent_line(slide, 1.5, 2.85, 2.5)
add_textbox(slide, 1.5, 3.0, 10, 0.6, "——以苏宁易购数码配件为例", font_size=24, color=ACCENT, bold=False)

# 信息区域
add_textbox(slide, 1.5, 4.2, 5, 0.5, "《数据采集与处理》课程项目化考核", font_size=18, color=LIGHT_GRAY)
add_textbox(slide, 1.5, 4.8, 4, 0.4, "专业：数据科学与大数据技术", font_size=16, color=MID_GRAY)
add_textbox(slide, 1.5, 5.2, 4, 0.4, "年级：2024级", font_size=16, color=MID_GRAY)
add_textbox(slide, 1.5, 5.6, 6, 0.5, "学生：雷博闻　　指导教师：邹小艳", font_size=16, color=MID_GRAY)
add_textbox(slide, 1.5, 6.1, 4, 0.4, "2026年6月", font_size=16, color=MID_GRAY)

# 底部装饰
bot_line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(7.35), Inches(13.333), Pt(3))
bot_line.fill.solid(); bot_line.fill.fore_color.rgb = ACCENT; bot_line.line.fill.background()

# ══════════════════════════════════════════
# 第2页：目录
# ══════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, DARK_BG)
add_section_header(slide, "目  录", "CONTENTS")
add_slide_number(slide, 2)

toc_items = [
    ("01", "研究背景与意义", "为什么做这个研究"),
    ("02", "研究目标与内容", "做什么，怎么做"),
    ("03", "相关技术与工具", "用了哪些技术"),
    ("04", "系统总体架构", "系统是怎么设计的"),
    ("05", "数据采集模块", "怎么爬数据"),
    ("06", "数据清洗模块", "怎么处理脏数据"),
    ("07", "统计分析与可视化", "怎么分析展示"),
    ("08", "实验结果与分析", "得到了什么结果"),
    ("09", "系统不足与展望", "还有什么改进空间"),
]

for i, (num, title, desc) in enumerate(toc_items):
    row = i // 3
    col = i % 3
    left = 0.6 + col * 4.1
    top = 3.2 + row * 1.4

    card = add_rounded_card(slide, left, top, 3.8, 1.1)
    tf = card.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = num
    p.font.size = Pt(32)
    p.font.color.rgb = ACCENT
    p.font.bold = True
    p.font.name = 'Microsoft YaHei'
    p.alignment = PP_ALIGN.LEFT

    add_para(tf, title, font_size=16, color=WHITE, bold=True, space_before=Pt(2))
    add_para(tf, desc, font_size=11, color=MID_GRAY, space_before=Pt(1))

# ══════════════════════════════════════════
# 第3页：研究背景与意义
# ══════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, DARK_BG)
add_section_header(slide, "研究背景与意义", "BACKGROUND & SIGNIFICANCE")
add_slide_number(slide, 3)

# 左侧：研究背景
card1 = add_rounded_card(slide, 5.0, 1.0, 7.8, 2.8)
tf = card1.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "📖 研究背景"
p.font.size = Pt(18); p.font.color.rgb = ACCENT; p.font.bold = True; p.font.name = 'Microsoft YaHei'

bullets_bg = [
    "电子商务行业快速发展，电商平台积累海量商品价格、销量、评论数据",
    "网络购物用户规模突破10亿（CNNIC 2025），网络零售交易额持续攀升",
    "传统人工统计数据效率低下、数据量有限，难以实现大批量实时汇总",
    "数码配件品类产品迭代快、品牌多、价格波动频繁，数据价值突出",
    "Python凭丰富爬虫、分析类开源库，成为低成本电商数据采集的主流方式",
    "非结构化网页原始数据杂乱，需要标准化处理流程完成数据优化"
]
for b in bullets_bg:
    add_bullet(tf, f"▸ {b}", font_size=12, color=LIGHT_GRAY)

# 右侧：研究意义
card2 = add_rounded_card(slide, 5.0, 4.1, 3.7, 3.0)
tf2 = card2.text_frame
tf2.word_wrap = True
p2 = tf2.paragraphs[0]
p2.text = "💡 理论意义"
p2.font.size = Pt(18); p2.font.color.rgb = ACCENT2; p2.font.bold = True; p2.font.name = 'Microsoft YaHei'
for b in ["深化爬虫原理、数据预处理算法理解", "完善非结构化→结构化数据实践研究"]:
    add_bullet(tf2, f"▸ {b}", font_size=12, color=LIGHT_GRAY)

card3 = add_rounded_card(slide, 9.1, 4.1, 3.7, 3.0)
tf3 = card3.text_frame
tf3.word_wrap = True
p3 = tf3.paragraphs[0]
p3.text = "🔧 实践意义"
p3.font.size = Pt(18); p3.font.color.rgb = ACCENT3; p3.font.bold = True; p3.font.name = 'Microsoft YaHei'
for b in ["快速获取电商行业实时行情", "为消费者比价选购提供参考", "为店铺经营定价提供数据支撑", "契合大数据行业岗位实操需求"]:
    add_bullet(tf3, f"▸ {b}", font_size=12, color=LIGHT_GRAY)

# 核心问题突出
add_textbox(slide, 0.6, 3.2, 4.0, 0.5, "核心问题", font_size=20, color=ACCENT, bold=True)
add_textbox(slide, 0.6, 3.7, 4.0, 0.4, "如何从海量非结构化网页数据中", font_size=14, color=LIGHT_GRAY)
add_textbox(slide, 0.6, 4.0, 4.0, 0.4, "自动化采集、清洗、分析商品数据？", font_size=14, color=LIGHT_GRAY)

# ══════════════════════════════════════════
# 第4页：研究目标与内容
# ══════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, DARK_BG)
add_section_header(slide, "研究目标与内容", "OBJECTIVES & CONTENTS")
add_slide_number(slide, 4)

# 四个目标卡片
objectives = [
    ("🎯", "自动化爬取", "实现苏宁易购数码配件商品\n名称、售价、月销量、评价数\n等核心字段的自动化采集"),
    ("🧹", "数据清洗", "开展缺失值处理、异常值检测\n数据类型转换、文本清洗\n建立标准化数据处理流水线"),
    ("📊", "统计分析", "价格分布、销量排行\n价格-销量关系、店铺维度\n多角度描述性统计分析"),
    ("📈", "可视化展示", "价格直方图、销量柱状图\n散点关系图、店铺饼图\n直观呈现分析结论"),
]

for i, (emoji, title, desc) in enumerate(objectives):
    left = 0.6 + i * 3.1
    card = add_rounded_card(slide, left, 3.0, 2.9, 4.2)
    tf = card.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = f"{emoji} 目标{i+1}"
    p.font.size = Pt(18); p.font.color.rgb = ACCENT; p.font.bold = True; p.font.name = 'Microsoft YaHei'
    p.alignment = PP_ALIGN.CENTER
    add_para(tf, title, font_size=16, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER, space_before=Pt(8))
    for line in desc.split('\n'):
        add_para(tf, f"▸ {line.strip()}", font_size=12, color=LIGHT_GRAY, alignment=PP_ALIGN.LEFT, space_before=Pt(4))

# ══════════════════════════════════════════
# 第5页：相关技术与工具
# ══════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, DARK_BG)
add_section_header(slide, "相关技术与工具", "TECHNOLOGIES & TOOLS")
add_slide_number(slide, 5)

techs = [
    ("Requests", "HTTP请求库", "发起GET/POST请求\n管理Cookies与Session\n伪装浏览器请求头", ACCENT),
    ("BeautifulSoup", "HTML解析库", "CSS选择器定位节点\nfind/find_all精准提取\n多组选择器容错匹配", ACCENT2),
    ("Pandas", "数据分析库", "DataFrame数据操作\n缺失值处理、类型转换\ndescribe/groupby/sort", ACCENT3),
    ("NumPy", "科学计算库", "描述性统计计算\n数组操作与变换\n相关系数矩阵", RGBColor(0xFF, 0xD7, 0x00)),
    ("Matplotlib", "可视化库", "直方图/柱状图/散点图/饼图\n中文字体配置\n高DPI图表输出", RGBColor(0x00, 0xE6, 0x76)),
]

for i, (name, role, desc, color) in enumerate(techs):
    left = 0.3 + i * 2.6
    card = add_rounded_card(slide, left, 3.0, 2.4, 4.2)
    tf = card.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = name
    p.font.size = Pt(20); p.font.color.rgb = color; p.font.bold = True; p.font.name = 'Microsoft YaHei'
    p.alignment = PP_ALIGN.CENTER
    add_para(tf, role, font_size=12, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER, space_before=Pt(4))
    add_accent_line_small = card.text_frame
    for line in desc.split('\n'):
        add_para(tf, f"▸ {line.strip()}", font_size=11, color=LIGHT_GRAY, alignment=PP_ALIGN.LEFT, space_before=Pt(4))

# ══════════════════════════════════════════
# 第6页：系统总体架构
# ══════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, DARK_BG)
add_section_header(slide, "系统总体架构", "SYSTEM ARCHITECTURE")
add_slide_number(slide, 6)

# 架构流程图 - 水平流程
modules = [
    ("数据采集模块", "Requests\nBeautifulSoup", "苏宁易购\n商品列表页\n详情页", ACCENT),
    ("数据清洗模块", "Pandas\n正则表达式", "缺失值填充\n异常值过滤\n类型转换", ACCENT2),
    ("统计分析模块", "NumPy\nPandas", "描述性统计\n价格分布\n销量排行", ACCENT3),
    ("可视化模块", "Matplotlib", "直方图\n柱状图\n散点图\n饼图", RGBColor(0xFF, 0xD7, 0x00)),
]

for i, (name, tech, content, color) in enumerate(modules):
    left = 0.4 + i * 3.2
    # 模块卡片
    card = add_rounded_card(slide, left, 3.0, 2.9, 3.5)
    tf = card.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = name
    p.font.size = Pt(16); p.font.color.rgb = color; p.font.bold = True; p.font.name = 'Microsoft YaHei'
    p.alignment = PP_ALIGN.CENTER
    add_para(tf, f"技术：{tech.split(chr(10))[0]}+{tech.split(chr(10))[1] if len(tech.split(chr(10)))>1 else ''}", font_size=11, color=MID_GRAY, alignment=PP_ALIGN.CENTER, space_before=Pt(4))
    add_para(tf, "──"*10, font_size=10, color=color, alignment=PP_ALIGN.CENTER, space_before=Pt(4))
    for line in content.split('\n'):
        add_para(tf, f"▸ {line.strip()}", font_size=12, color=LIGHT_GRAY, alignment=PP_ALIGN.LEFT, space_before=Pt(3))

    # 箭头（不是最后一个）
    if i < len(modules) - 1:
        arrow_left = left + 3.0
        arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(arrow_left), Inches(4.3), Inches(0.35), Inches(0.35))
        arrow.fill.solid(); arrow.fill.fore_color.rgb = color; arrow.line.fill.background()

# 底部数据流说明
add_textbox(slide, 0.6, 6.9, 12, 0.4, "数据流：原始网页 → CSV/Excel → 数据清洗 → 干净数据集 → 统计分析 → 图表输出（松耦合流水线协作）", font_size=12, color=MID_GRAY, alignment=PP_ALIGN.CENTER)

# ══════════════════════════════════════════
# 第7页：数据采集模块
# ══════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, DARK_BG)
add_section_header(slide, "数据采集模块", "DATA COLLECTION MODULE")
add_slide_number(slide, 7)

# 左侧：爬虫流程
card1 = add_rounded_card(slide, 5.0, 1.0, 3.8, 3.0)
tf1 = card1.text_frame; tf1.word_wrap = True
p1 = tf1.paragraphs[0]
p1.text = "🕷️ 爬虫工作流程"
p1.font.size = Pt(18); p1.font.color.rgb = ACCENT; p1.font.bold = True; p1.font.name = 'Microsoft YaHei'
steps = [
    "① 构造目标URL，设置请求头",
    "② 发送GET请求，获取HTML",
    "③ BeautifulSoup解析DOM树",
    "④ CSS选择器遍历商品卡片",
    "⑤ 提取：名称/价格/销量/评价/店铺",
    "⑥ 翻页继续采集 → 达页数上限",
    "⑦ DataFrame → CSV/Excel输出",
]
for s in steps:
    add_bullet(tf1, s, font_size=12, color=LIGHT_GRAY)

# 右侧：反爬策略
card2 = add_rounded_card(slide, 9.2, 1.0, 3.8, 3.0)
tf2 = card2.text_frame; tf2.word_wrap = True
p2 = tf2.paragraphs[0]
p2.text = "🛡️ 反爬虫应对策略"
p2.font.size = Pt(18); p2.font.color.rgb = ACCENT2; p2.font.bold = True; p2.font.name = 'Microsoft YaHei'
strategies = [
    "随机延迟2-4秒 (random.uniform)",
    "仿真浏览器请求头 (User-Agent)",
    "Session保持Cookie连续性",
    "请求超时与重试机制 (max 3次)",
    "运行结果：零次触发验证码拦截",
]
for s in strategies:
    add_bullet(tf2, f"▸ {s}", font_size=12, color=LIGHT_GRAY)

# 数据字段表
card3 = add_rounded_card(slide, 5.0, 4.3, 8.0, 2.8)
tf3 = card3.text_frame; tf3.word_wrap = True
p3 = tf3.paragraphs[0]
p3.text = "📋 采集数据字段设计"
p3.font.size = Pt(16); p3.font.color.rgb = ACCENT3; p3.font.bold = True; p3.font.name = 'Microsoft YaHei'
fields_table = [
    "product_name → 商品名称        price → 商品售价（¥）",
    "monthly_sales → 月销量          review_count → 累计评价数",
    "shop_name → 店铺名称            crawl_time → 采集时间戳",
]
for f in fields_table:
    add_bullet(tf3, f"▸ {f}", font_size=12, color=LIGHT_GRAY)

# 左侧：统计数字
add_stat_card(slide, 0.6, 1.0, 4.0, 1.5, "526条", "原始商品记录")
add_stat_card(slide, 0.6, 2.8, 4.0, 1.5, "15页", "采集列表页数")
add_stat_card(slide, 0.6, 4.6, 4.0, 1.5, "237秒", "采集总耗时")

# ══════════════════════════════════════════
# 第8页：数据清洗模块
# ══════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, DARK_BG)
add_section_header(slide, "数据清洗模块", "DATA CLEANING MODULE")
add_slide_number(slide, 8)

# 数据质量问题
add_textbox(slide, 0.6, 3.0, 4.0, 0.5, "原始数据质量问题", font_size=18, color=ACCENT3, bold=True)
issues = ["销量/评价数为空（新品无数据）", "价格含\u00a5符号和千分位逗号", "销量含「万+」等中文修饰", "商品名含多余空格、HTML实体"]
for i, issue in enumerate(issues):
    add_textbox(slide, 0.6, 3.6 + i * 0.45, 4.0, 0.4, f"⚠ {issue}", font_size=13, color=LIGHT_GRAY)

# 清洗流水线
card = add_rounded_card(slide, 5.0, 3.0, 8.0, 4.2)
tf = card.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "🔧 数据清洗流水线（6步骤）"
p.font.size = Pt(18); p.font.color.rgb = ACCENT; p.font.bold = True; p.font.name = 'Microsoft YaHei'
cleaning_steps = [
    ("缺失值处理", "fillna(0) / \"未知店铺\" / dropna删除"),
    ("价格字段清洗", "正则去除¥、逗号、空格 → 转float"),
    ("销量/评价解析", "识别「万」->x10000  |  去除「+」号 -> 转int"),
    ("文本清洗", "去除多余空格、HTML实体、特殊符号"),
    ("异常值过滤", "价格范围[0.01, 99999]  |  明显不合理数值"),
    ("类型统一转换", "数值→int/float  文本→str"),
]
for step, detail in cleaning_steps:
    add_bullet(tf, f"▸ {step}：{detail}", font_size=12, color=LIGHT_GRAY)

# 左侧效果统计
add_stat_card(slide, 0.6, 5.0, 4.0, 1.5, "96.2%", "数据有效保留率 (506/526)")

# ══════════════════════════════════════════
# 第9页：统计分析
# ══════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, DARK_BG)
add_section_header(slide, "统计分析", "STATISTICAL ANALYSIS")
add_slide_number(slide, 9)

# 描述统计
card1 = add_rounded_card(slide, 5.0, 1.0, 8.0, 2.6)
tf1 = card1.text_frame; tf1.word_wrap = True
p = tf1.paragraphs[0]
p.text = "📊 描述性统计关键指标（506条有效数据）"
p.font.size = Pt(16); p.font.color.rgb = ACCENT; p.font.bold = True; p.font.name = 'Microsoft YaHei'
stats = [
    "价格：均值 ¥68.42 | 中位数 ¥39.90 | 标准差 127.35 | 最小 ¥5.90 | 最大 ¥1,299.00",
    "月销量：均值 3,847 | 中位数 520 | 标准差 15,840 | 范围 0 ~ 100,000+",
    "价格右偏长尾分布：中位数(39.90) ≪ 均值(68.42)，少数高价商品拉高整体均价",
]
for s in stats:
    add_bullet(tf1, f"▸ {s}", font_size=12, color=LIGHT_GRAY)

# 价格区间分布
card2 = add_rounded_card(slide, 5.0, 3.9, 3.8, 3.3)
tf2 = card2.text_frame; tf2.word_wrap = True
p2 = tf2.paragraphs[0]
p2.text = "💰 价格区间分布"
p2.font.size = Pt(16); p2.font.color.rgb = ACCENT2; p2.font.bold = True; p2.font.name = 'Microsoft YaHei'
prices = [
    "0-50元：56.3%（数据线/手机壳/贴膜）",
    "50-100元：25.1%（充电器/移动电源）",
    "100-200元：11.7%（中高端耳机）",
    "200元以上：6.9%（高端品牌配件）",
]
for p_ in prices:
    add_bullet(tf2, f"▸ {p_}", font_size=12, color=LIGHT_GRAY)

# 销量分析
card3 = add_rounded_card(slide, 9.2, 3.9, 3.8, 3.3)
tf3 = card3.text_frame; tf3.word_wrap = True
p3 = tf3.paragraphs[0]
p3.text = "🔥 销量排行分析"
p3.font.size = Pt(16); p3.font.color.rgb = ACCENT3; p3.font.bold = True; p3.font.name = 'Microsoft YaHei'
sales = [
    "热销品价格集中在9.9-39.9元",
    "Top1：Type-C快充数据线 10万+件",
    "Top10占总销量约42%",
    "高性价比基础配件为核心",
]
for s_ in sales:
    add_bullet(tf3, f"▸ {s_}", font_size=12, color=LIGHT_GRAY)

# 左侧洞察
add_textbox(slide, 0.6, 1.0, 4.0, 0.5, "关键发现", font_size=20, color=ACCENT, bold=True)
insights = [
    "价格-销量负相关（r=-0.437, p<0.01）",
    "低价高销量趋势，0-50元区间销量最广",
    "品牌旗舰商品在200-500元仍维持较高销量",
    "头部集中效应：前5店铺占38%商品数",
    "苏宁自营旗舰店占超15%商品条目",
    "共涉及87家店铺，前10家占比超50%",
]
for ins in insights:
    add_textbox(slide, 0.6, 1.7 + insights.index(ins) * 0.5, 4.0, 0.4, f"▸ {ins}", font_size=13, color=LIGHT_GRAY)

# ══════════════════════════════════════════
# 第10页：可视化图表
# ══════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, DARK_BG)
add_section_header(slide, "可视化图表", "DATA VISUALIZATION")
add_slide_number(slide, 10)

charts = [
    ("📊 价格分布直方图", "bins=30, KDE叠加\n展示价格集中区间与分布形态", ACCENT),
    ("📊 销量Top-N柱状图", "按销量降序排列\n渐变色调，数值标签", ACCENT2),
    ("📊 价格-销量散点图", "线性回归趋势线\n颜色映射区分店铺", ACCENT3),
    ("📊 店铺占比饼图", "各店铺商品数量扇区\n头部店铺突出显示", RGBColor(0xFF, 0xD7, 0x00)),
]

for i, (name, desc, color) in enumerate(charts):
    left = 0.4 + i * 3.2
    card = add_rounded_card(slide, left, 3.0, 2.9, 3.2)
    tf = card.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = name
    p.font.size = Pt(16); p.font.color.rgb = color; p.font.bold = True; p.font.name = 'Microsoft YaHei'
    p.alignment = PP_ALIGN.CENTER
    for line in desc.split('\n'):
        add_para(tf, f"▸ {line.strip()}", font_size=12, color=LIGHT_GRAY, alignment=PP_ALIGN.LEFT, space_before=Pt(6))

# 图表配置说明
config_card = add_rounded_card(slide, 0.4, 6.5, 12.5, 0.7)
tf_cfg = config_card.text_frame; tf_cfg.word_wrap = True
p_cfg = tf_cfg.paragraphs[0]
p_cfg.text = "图表配置：中文字体 SimHei | DPI=150 | 尺寸 10×6 英寸 | PNG格式输出 | 坐标轴标签/标题/网格线完备"
p_cfg.font.size = Pt(13); p_cfg.font.color.rgb = ACCENT; p_cfg.font.bold = True; p_cfg.font.name = 'Microsoft YaHei'
p_cfg.alignment = PP_ALIGN.CENTER

# ══════════════════════════════════════════
# 第11页：实验结果总览
# ══════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, DARK_BG)
add_section_header(slide, "实验结果总览", "EXPERIMENT RESULTS")
add_slide_number(slide, 11)

# 四个核心指标大卡片
add_stat_card(slide, 0.6, 1.0, 2.9, 2.2, "526", "原始商品记录数", ACCENT)
add_stat_card(slide, 3.8, 1.0, 2.9, 2.2, "506", "有效数据记录数", ACCENT2)
add_stat_card(slide, 7.0, 1.0, 2.9, 2.2, "96.2%", "数据有效保留率", ACCENT3)
add_stat_card(slide, 10.2, 1.0, 2.9, 2.2, "0次", "反爬触发次数", RGBColor(0x00, 0xE6, 0x76))

# 详细结果
results = [
    ("采集结果", "15页商品列表 | 237秒总耗时 | 98.7%请求成功率 | 平均15.8秒/页 | 0.45秒/商品"),
    ("清洗结果", "过滤20条无效记录 | 87条销量/评价补零 | 43条店铺名补「未知店铺」 | 有效保留率96.2%"),
    ("价格分析", "均值¥68.42 | 中位数¥39.90 | 右偏长尾分布 | 56.3%商品在0-50元区间"),
    ("销量分析", "Top10占总销量42% | Top1商品月销10万+ | 热销品集中在9.9-39.9元"),
    ("店铺分析", "87家店铺 | 前5家占38% | 苏宁自营超15% | 前10家超50% | 头部集中显著"),
    ("价格-销量", "Pearson r = -0.437 (p<0.01) | 中等负相关 | 低价高销量趋势"),
]

for i, (title, detail) in enumerate(results):
    row = i // 2
    col = i % 2
    left = 0.6 + col * 6.3
    top = 3.6 + row * 1.2
    card = add_rounded_card(slide, left, top, 6.0, 1.0)
    tf = card.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = f"▸ {title}"
    p.font.size = Pt(14); p.font.color.rgb = ACCENT; p.font.bold = True; p.font.name = 'Microsoft YaHei'
    add_para(tf, detail, font_size=11, color=LIGHT_GRAY, space_before=Pt(2))

# ══════════════════════════════════════════
# 第12页：系统不足与展望
# ══════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, DARK_BG)
add_section_header(slide, "系统不足与展望", "LIMITATIONS & FUTURE WORK")
add_slide_number(slide, 12)

# 不足
add_textbox(slide, 0.6, 3.0, 5.5, 0.5, "⚠️ 当前局限性", font_size=20, color=ACCENT3, bold=True)
limitations = [
    "单线程同步架构，大规模采集效率不足",
    "未集成代理IP池与自适应频率调节",
    "数据存储仅依赖CSV/Excel文件",
    "分析维度基础，缺乏情感分析与预测模型",
    "静态图片输出，无交互式数据看板",
]
for i, lim in enumerate(limitations):
    add_textbox(slide, 0.6, 3.7 + i * 0.55, 5.5, 0.5, f"▸ {lim}", font_size=13, color=LIGHT_GRAY)

# 展望
add_textbox(slide, 7.0, 3.0, 6.0, 0.5, "🚀 未来改进方向", font_size=20, color=RGBColor(0x00, 0xE6, 0x76), bold=True)
future = [
    "异步爬虫 (aiohttp+asyncio) → 效率提升5-10倍",
    "Scrapy-Redis分布式架构 → 跨品类跨平台",
    "代理IP池 + 自适应频率 → 长期无人值守",
    "MySQL/MongoDB → 历史趋势分析与价格监控",
    "jieba分词 + SnowNLP → 评论情感分析",
    "Scikit-learn → 商品销量预测模型",
    "Streamlit → 交互式Web数据看板",
]
for i, fut in enumerate(future):
    add_textbox(slide, 7.0, 3.7 + i * 0.45, 6.0, 0.45, f"▸ {fut}", font_size=13, color=LIGHT_GRAY)

# ══════════════════════════════════════════
# 第13页：结论
# ══════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, DARK_BG)
add_section_header(slide, "结  论", "CONCLUSION")
add_slide_number(slide, 13)

conclusions = [
    ("✅ 全流程实现",
     "成功设计并实现了一套完整的电商数据采集与分析系统，涵盖数据采集、清洗、统计分析与可视化四大模块，采用模块化松耦合架构设计。"),
    ("✅ 高效采集验证",
     "系统实际采集526条苏宁易购数码配件商品记录，采集过程稳定无中断，请求成功率98.7%，零次触发反爬验证码。"),
    ("✅ 清洗效果显著",
     "6步骤清洗流水线处理后，数据有效保留率96.2%，成功处理缺失值、异常值、格式不一致等数据质量问题。"),
    ("✅ 分析结果丰富",
     "完成价格分布、销量排行、价格-销量关系、店铺维度等多角度分析，发现低价高销量趋势、头部店铺集中效应等关键洞察。"),
    ("✅ 可视化完备",
     "生成4类高质量统计图表（直方图、柱状图、散点图、饼图），支持中文，DPI=150，可直接用于论文与PPT展示。"),
    ("✅ 可复用性强",
     "系统代码结构清晰、可扩展，为电商市场调研、竞品分析与选品决策提供了可靠的自动化工具与技术方案。"),
]

for i, (title, desc) in enumerate(conclusions):
    left = 0.4 + (i % 3) * 4.2
    top = 3.0 + (i // 3) * 2.3
    card = add_rounded_card(slide, left, top, 3.9, 2.0)
    tf = card.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(16); p.font.color.rgb = ACCENT; p.font.bold = True; p.font.name = 'Microsoft YaHei'
    add_para(tf, desc, font_size=12, color=LIGHT_GRAY, space_before=Pt(8))

# ══════════════════════════════════════════
# 第14页：致谢
# ══════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide, DARK_BG)

# 装饰
deco1 = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.15), Inches(7.5))
deco1.fill.solid(); deco1.fill.fore_color.rgb = ACCENT; deco1.line.fill.background()
bot_line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(7.35), Inches(13.333), Pt(3))
bot_line.fill.solid(); bot_line.fill.fore_color.rgb = ACCENT; bot_line.line.fill.background()

add_textbox(slide, 0, 1.8, 13.333, 1.0, "感谢聆听", font_size=52, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
add_accent_line(slide, 5.5, 3.0, 2.333, ACCENT)
add_textbox(slide, 0, 3.3, 13.333, 0.6, "基于Python爬虫的电商商品数据采集与分析研究", font_size=22, color=ACCENT, alignment=PP_ALIGN.CENTER)
add_textbox(slide, 0, 4.0, 13.333, 0.5, "——以苏宁易购数码配件为例", font_size=18, color=MID_GRAY, alignment=PP_ALIGN.CENTER)
add_textbox(slide, 0, 5.0, 13.333, 0.5, "雷博闻　　20240584109", font_size=18, color=LIGHT_GRAY, alignment=PP_ALIGN.CENTER)
add_textbox(slide, 0, 5.5, 13.333, 0.5, "指导教师：邹小艳　　2026年6月", font_size=16, color=MID_GRAY, alignment=PP_ALIGN.CENTER)
add_textbox(slide, 0, 6.3, 13.333, 0.5, "数据科学与大数据技术　·　2024级", font_size=14, color=MID_GRAY, alignment=PP_ALIGN.CENTER)

# ─── 保存 ───
output_path = r"C:\Users\suandetian\.openclaw\workspace\电商数据采集与分析_答辩PPT.pptx"
prs.save(output_path)
print(f"PPT已生成：{output_path}")
print(f"共 {len(prs.slides)} 页幻灯片")
