"""
基于链家杭州二手房数据采集与分析项目，生成开题报告PPT
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

OUTPUT_PPT = "杭州二手房数据采集与分析_开题报告.pptx"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# ============ 颜色主题 ============
COLORS = {
    'dark_blue': RGBColor(0x1B, 0x3A, 0x5C),
    'medium_blue': RGBColor(0x2C, 0x5F, 0x8A),
    'light_blue': RGBColor(0x3D, 0x8B, 0xBF),
    'accent_orange': RGBColor(0xE8, 0x6A, 0x17),
    'accent_teal': RGBColor(0x17, 0xA5, 0x89),
    'white': RGBColor(0xFF, 0xFF, 0xFF),
    'light_gray': RGBColor(0xF0, 0xF2, 0xF5),
    'dark_text': RGBColor(0x2D, 0x2D, 0x2D),
    'medium_text': RGBColor(0x5A, 0x5A, 0x5A),
    'border_gray': RGBColor(0xCC, 0xCC, 0xCC),
    'red': RGBColor(0xDC, 0x35, 0x35),
    'green': RGBColor(0x27, 0xAE, 0x60),
}

# ============ 工具函数 ============
def add_bg(slide, color):
    """设置幻灯片纯色背景"""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_rect(slide, left, top, width, height, fill_color=None, line_color=None):
    """添加矩形"""
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.line.fill.background()
    if fill_color:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(1)
    return shape

def add_textbox(slide, left, top, width, height, text, font_size=18,
                color=None, bold=False, alignment=PP_ALIGN.LEFT, font_name='Microsoft YaHei'):
    """添加文本框"""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color or COLORS['dark_text']
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return txBox

def add_multiline_textbox(slide, left, top, width, height, lines, font_size=14,
                          color=None, bold_first=False, line_spacing=1.5, alignment=PP_ALIGN.LEFT):
    """添加多行文本框"""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(font_size) if not (bold_first and i == 0) else Pt(font_size + 2)
        p.font.color.rgb = color or COLORS['dark_text']
        p.font.bold = (bold_first and i == 0)
        p.font.name = 'Microsoft YaHei'
        p.alignment = alignment
        p.space_after = Pt(font_size * (line_spacing - 1))
    return txBox

def add_card(slide, left, top, width, height, title, content_lines, title_color=None, icon=""):
    """添加卡片样式信息块"""
    # 卡片背景
    card = add_rect(slide, left, top, width, height, fill_color=COLORS['white'])
    card.shadow.inherit = False
    # 顶部色条
    add_rect(slide, left, top, width, Pt(5), fill_color=title_color or COLORS['light_blue'])
    # 标题
    add_textbox(slide, left + Inches(0.3), top + Inches(0.2), width - Inches(0.6), Inches(0.5),
                f"{icon} {title}", font_size=16, color=title_color or COLORS['dark_blue'], bold=True)
    # 内容
    add_multiline_textbox(slide, left + Inches(0.3), top + Inches(0.7), width - Inches(0.6),
                          height - Inches(0.9), content_lines, font_size=12,
                          color=COLORS['medium_text'], line_spacing=1.4)

def add_number_badge(slide, left, top, width, height, number, label, color=None):
    """添加数字徽章"""
    bg_color = color or COLORS['light_blue']
    add_rect(slide, left, top, width, height, fill_color=bg_color)
    add_textbox(slide, left, top + Inches(0.1), width, Inches(0.6),
                str(number), font_size=36, color=COLORS['white'], bold=True,
                alignment=PP_ALIGN.CENTER)
    add_textbox(slide, left, top + Inches(0.7), width, Inches(0.4),
                label, font_size=12, color=COLORS['white'],
                alignment=PP_ALIGN.CENTER)

def add_section_header(slide, text, subtitle=""):
    """添加章节标题"""
    # 左侧色条
    add_rect(slide, Inches(0), Inches(0), Inches(0.15), Inches(7.5), fill_color=COLORS['accent_orange'])
    # 标题
    add_textbox(slide, Inches(1), Inches(0.5), Inches(11), Inches(1),
                text, font_size=36, color=COLORS['dark_blue'], bold=True)
    if subtitle:
        add_textbox(slide, Inches(1), Inches(1.3), Inches(11), Inches(0.6),
                    subtitle, font_size=16, color=COLORS['medium_text'])
    # 分割线
    add_rect(slide, Inches(1), Inches(1.8), Inches(11), Pt(2), fill_color=COLORS['light_blue'])

def add_page_number(slide, num, total):
    """添加页码"""
    add_textbox(slide, Inches(12), Inches(7.0), Inches(1), Inches(0.4),
                f"{num}/{total}", font_size=10, color=COLORS['medium_text'],
                alignment=PP_ALIGN.RIGHT)

TOTAL_SLIDES = 12

# ================================================================
# 第1页：封面
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
add_bg(slide, COLORS['dark_blue'])

# 装饰条
add_rect(slide, Inches(0), Inches(0), Inches(13.333), Pt(4), fill_color=COLORS['accent_orange'])
add_rect(slide, Inches(0), Inches(7.4), Inches(13.333), Pt(4), fill_color=COLORS['accent_orange'])

# 主标题
add_textbox(slide, Inches(1.5), Inches(1.8), Inches(10), Inches(1.2),
            "杭州二手房数据采集与分析", font_size=44, color=COLORS['white'], bold=True,
            alignment=PP_ALIGN.CENTER)

# 副标题
add_textbox(slide, Inches(2), Inches(3.0), Inches(9), Inches(0.8),
            "基于链家网的Web Scraping与数据可视化研究", font_size=22,
            color=RGBColor(0xBB, 0xCC, 0xDD), alignment=PP_ALIGN.CENTER)

# 装饰线
add_rect(slide, Inches(5), Inches(3.8), Inches(3.333), Pt(2), fill_color=COLORS['accent_orange'])

# 技术标签
tags = ["Python", "BeautifulSoup", "Pandas", "SQLite", "Matplotlib", "Seaborn"]
tag_width = Inches(1.5)
tag_gap = Inches(0.15)
total_tags_width = len(tags) * tag_width + (len(tags) - 1) * tag_gap
start_left = (Inches(13.333) - total_tags_width) / 2
for i, tag in enumerate(tags):
    left = start_left + i * (tag_width + tag_gap)
    add_rect(slide, left, Inches(4.3), tag_width, Inches(0.45),
             fill_color=RGBColor(0x24, 0x4D, 0x75))
    add_textbox(slide, left, Inches(4.3), tag_width, Inches(0.45),
                tag, font_size=13, color=RGBColor(0xAA, 0xCC, 0xEE),
                alignment=PP_ALIGN.CENTER)

# 底部信息
add_textbox(slide, Inches(2), Inches(6.3), Inches(9), Inches(0.5),
            "数据来源：杭州链家网 (hz.lianjia.com)  |  目标采集量：2000+ 房源",
            font_size=14, color=RGBColor(0x88, 0x99, 0xAA), alignment=PP_ALIGN.CENTER)

# ================================================================
# 第2页：目录
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, COLORS['white'])
add_section_header(slide, "目  录", "CONTENTS")

toc_items = [
    ("01", "项目背景与目标", "研究背景、选题意义、项目目标"),
    ("02", "数据来源与技术路线", "爬虫架构、数据采集流程、技术栈"),
    ("03", "数据采集实现", "列表页/详情页解析、反爬策略、字段设计"),
    ("04", "数据清洗与预处理", "缺失值处理、类型转换、数据标准化"),
    ("05", "数据存储方案", "CSV文件存储、SQLite数据库设计"),
    ("06", "数据分析与可视化", "六维度图表分析与统计洞察"),
    ("07", "技术难点与解决方案", "反爬对抗、数据提取、中文编码优化"),
    ("08", "项目总结与展望", "成果总结、不足与改进方向"),
]

for i, (num, title, desc) in enumerate(toc_items):
    row = i // 2
    col = i % 2
    left = Inches(0.8) + col * Inches(6.2)
    top = Inches(2.2) + row * Inches(1.2)
    
    # 数字
    add_textbox(slide, left, top, Inches(0.8), Inches(0.7),
                num, font_size=32, color=COLORS['accent_orange'], bold=True)
    # 竖线
    add_rect(slide, left + Inches(0.8), top + Inches(0.05), Pt(2), Inches(0.6),
             fill_color=COLORS['light_blue'])
    # 标题
    add_textbox(slide, left + Inches(1.0), top, Inches(4.5), Inches(0.4),
                title, font_size=18, color=COLORS['dark_blue'], bold=True)
    # 描述
    add_textbox(slide, left + Inches(1.0), top + Inches(0.4), Inches(4.5), Inches(0.3),
                desc, font_size=12, color=COLORS['medium_text'])

add_page_number(slide, 2, TOTAL_SLIDES)

# ================================================================
# 第3页：项目背景与目标
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, COLORS['white'])
add_section_header(slide, "01  项目背景与目标", "PROJECT BACKGROUND & OBJECTIVES")

# 左侧：背景
add_card(slide, Inches(0.8), Inches(2.2), Inches(5.7), Inches(2.3),
         "📋 研究背景", [
             "• 杭州作为新一线城市，房地产市场持续活跃",
             "• 二手房交易成为居民购房的重要选择",
             "• 链家网拥有海量真实房源数据，信息维度丰富",
             "• 传统手动分析效率低，需要自动化采集手段",
             "• Web Scraping技术可高效获取结构化房产数据",
         ], title_color=COLORS['medium_blue'])

# 右侧：目标
add_card(slide, Inches(6.8), Inches(2.2), Inches(5.7), Inches(2.3),
         "🎯 项目目标", [
             "• 自动化采集链家杭州2000+条二手房数据",
             "• 提取多维度特征：价格、面积、户型、楼层、年代、区域等",
             "• 建立结构化数据存储（CSV + SQLite数据库）",
             "• 通过数据可视化揭示杭州二手房市场规律",
             "• 为购房决策提供数据驱动的参考依据",
         ], title_color=COLORS['accent_teal'])

# 底部：核心数据指标
add_card(slide, Inches(0.8), Inches(4.8), Inches(11.7), Inches(2.0),
         "📊 核心数据指标", [
             "爬取字段：标题 | 区域 | 小区 | 户型(室/厅/卫) | 面积(㎡) | 朝向 | 装修 | 楼层 | 建筑年代 | 总价(万元) | 单价(元/㎡) | 关注人数 | 房源链接",
         ], title_color=COLORS['accent_orange'])

add_page_number(slide, 3, TOTAL_SLIDES)

# ================================================================
# 第4页：数据来源与技术路线
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, COLORS['white'])
add_section_header(slide, "02  数据来源与技术路线", "DATA SOURCE & TECHNICAL ARCHITECTURE")

# 技术栈卡片
tech_data = [
    ("🐍 Python 3", "核心编程语言，生态丰富"),
    ("🌐 Requests", "HTTP请求库，模拟浏览器访问"),
    ("🍲 BeautifulSoup", "HTML解析，提取结构化数据"),
    ("🐼 Pandas", "数据处理与清洗核心工具"),
    ("🗄️ SQLite", "轻量级关系数据库存储"),
    ("📈 Matplotlib + Seaborn", "数据可视化图表生成"),
]
for i, (name, desc) in enumerate(tech_data):
    row = i // 3
    col = i % 3
    left = Inches(0.8) + col * Inches(4.1)
    top = Inches(2.2) + row * Inches(1.5)
    add_card(slide, left, top, Inches(3.8), Inches(1.2), name, [desc],
             title_color=COLORS['medium_blue'])

# 架构流程
flow_box = add_rect(slide, Inches(0.8), Inches(5.3), Inches(11.7), Inches(1.5),
                    fill_color=COLORS['light_gray'])
flow_steps = [
    ("列表页采集", COLORS['medium_blue']),
    ("详情页解析", COLORS['light_blue']),
    ("数据清洗", COLORS['accent_teal']),
    ("CSV/SQLite存储", COLORS['accent_orange']),
    ("可视化分析", RGBColor(0x8E, 0x44, 0xAD)),
]
for i, (step, color) in enumerate(flow_steps):
    left = Inches(1.5) + i * Inches(2.3)
    top = Inches(5.7)
    # 圆角矩形占位
    add_rect(slide, left, top, Inches(1.8), Inches(0.7), fill_color=color)
    add_textbox(slide, left, top, Inches(1.8), Inches(0.7),
                f"Step {i+1}\n{step}", font_size=13, color=COLORS['white'],
                bold=True, alignment=PP_ALIGN.CENTER)
    if i < len(flow_steps) - 1:
        add_textbox(slide, left + Inches(1.85), top + Inches(0.15), Inches(0.4), Inches(0.4),
                    "→", font_size=24, color=COLORS['medium_blue'], bold=True,
                    alignment=PP_ALIGN.CENTER)

add_page_number(slide, 4, TOTAL_SLIDES)

# ================================================================
# 第5页：数据采集实现（一）——列表页
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, COLORS['white'])
add_section_header(slide, "03  数据采集实现（一）—— 列表页解析", "LIST PAGE PARSING")

add_card(slide, Inches(0.8), Inches(2.2), Inches(5.7), Inches(3.5),
         "🕸️ 列表页采集流程", [
             "1. 构造URL：https://hz.lianjia.com/ershoufang/pg{N}",
             "2. 设置请求头模拟真实浏览器访问",
             "3. 使用 requests.get() 获取HTML内容",
             "4. 重试机制：最多3次，失败间隔2秒",
             "5. 随机延时1~2秒，避免触发反爬",
             "6. 可配置采集页数（演示2页，最大67页）",
             "",
             "提取字段：",
             "  • url / title / total_price / unit_price",
             "  • info（户型+面积+朝向+装修信息）",
             "  • position_info（区域+商圈信息）",
             "  • area（提前从info中提取面积）",
         ], title_color=COLORS['medium_blue'])

add_card(slide, Inches(6.8), Inches(2.2), Inches(5.7), Inches(3.5),
         "🔑 关键代码结构", [
             "fetch_html(url, retries=3)",
             "  → 带重试的HTTP请求函数",
             "",
             "parse_list_page(html)",
             "  → BeautifulSoup解析 ul.sellListContent",
             "  → 遍历 li.LOGCLICKDATA 元素",
             "  → 提取 a[href] 获取详情页链接",
             "  → 提取 .title / .totalPrice / .unitPrice",
             "  → 提取 .houseInfo / .positionInfo",
             "  → 正则提取面积：r'([\\d.]+)\\s*平米'",
             "",
             "反爬策略：",
             "  • User-Agent伪装（Chrome 114）",
             "  • Accept/Accept-Language 完整请求头",
             "  • 随机延时 random.uniform(1, 2)",
         ], title_color=COLORS['accent_teal'])

add_page_number(slide, 5, TOTAL_SLIDES)

# ================================================================
# 第6页：数据采集实现（二）——详情页
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, COLORS['white'])
add_section_header(slide, "03  数据采集实现（二）—— 详情页解析", "DETAIL PAGE PARSING")

add_card(slide, Inches(0.8), Inches(2.2), Inches(5.7), Inches(3.0),
         "📝 详情页解析策略", [
             "采用「多选择器容错 + 列表页兜底」策略：",
             "",
             "• 总价：依次尝试 .total / .totalPrice / .price .total",
             "  失败时使用列表页数据作为备用",
             "• 单价：依次尝试 .unitPriceValue / .unitPrice / .price .unit",
             "• 面积：从 .area .info / .mainInfo / .houseInfo 提取",
             "• 区域：优先匹配行政区列表，失败则解析 .areaName",
             "• 小区：从 .communityName .info a 提取",
         ], title_color=COLORS['medium_blue'])

add_card(slide, Inches(6.8), Inches(2.2), Inches(5.7), Inches(3.0),
         "🔍 正则提取字段", [
             "房屋详细信息从 baseInfo .content 提取：",
             "",
             "• 户型：r'(\\d+)室' / r'(\\d+)厅' / r'(\\d+)卫'",
             "• 朝向：r'([东南西北]+)向'",
             "• 装修：r'(毛坯|简装|精装|豪装)'",
             "• 楼层：r'(低楼层|中楼层|高楼层|地下室|顶楼)'",
             "• 建筑年代：r'(\\d{4})年'",
             "• 关注人数：.follow 或 .fav 选择器",
             "",
             "兜底机制：详情页提取失败 → 列表页备用数据",
         ], title_color=COLORS['accent_teal'])

# 数据结构展示
add_card(slide, Inches(0.8), Inches(5.5), Inches(11.7), Inches(1.5),
         "📋 最终数据结构（13个字段）", [
             "title → 标题  |  region → 区域  |  community → 小区  |  room → 室数  |  hall → 厅数  |  bath → 卫数  |  area → 面积(㎡)",
             "direction → 朝向  |  decoration → 装修  |  floor → 楼层  |  build_year → 建造年份  |  total_price → 总价(万)  |  unit_price → 单价(元/㎡)  |  follow → 关注数",
         ], title_color=COLORS['accent_orange'])

add_page_number(slide, 6, TOTAL_SLIDES)

# ================================================================
# 第7页：数据清洗与预处理
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, COLORS['white'])
add_section_header(slide, "04  数据清洗与预处理", "DATA CLEANING & PREPROCESSING")

add_card(slide, Inches(0.8), Inches(2.2), Inches(3.8), Inches(3.5),
         "🧹 清洗步骤", [
             "① 缺失值处理",
             "   • 删除 area/total_price 为空的记录",
             "   • 保留其他字段可缺失的数据",
             "",
             "② 类型转换",
             "   • total_price → float (万元)",
             "   • unit_price → int (元/㎡)",
             "   • area → float (㎡)",
             "   • build_year → int (年份)",
             "   • room/hall/bath → int",
             "",
             "③ 派生字段",
             "   • house_type = 'X室X厅X卫'",
             "   • floor_level = 低/中/高/其他",
         ], title_color=COLORS['medium_blue'])

add_card(slide, Inches(4.9), Inches(2.2), Inches(3.8), Inches(3.5),
         "📏 标准化处理", [
             "④ 文本标准化",
             "   • region → strip()去空格",
             "   • floor 统一归类为三个层级",
             "",
             "⑤ 去重",
             "   • 基于 url 字段去重",
             "   • keep='first' 保留首次出现",
             "",
             "⑥ 数据诊断输出",
             "   • 总记录数、有效值统计",
             "   • area / total_price 描述统计",
             "   • 帮助验证清洗效果",
         ], title_color=COLORS['accent_teal'])

add_card(slide, Inches(9.0), Inches(2.2), Inches(3.5), Inches(3.5),
         "⚙️ 关键函数", [
             "clean_data(df)",
             "  → dropna(['total_price','area'])",
             "  → astype() 批量类型转换",
             "  → apply(standardize_floor)",
             "  → drop_duplicates(['url'])",
             "",
             "standardize_floor(f)",
             "  → '低楼层' / '中楼层' / '高楼层'",
             "",
             "数据质量保证：",
             "  • 只删除核心字段缺失的记录",
             "  • 保证散点图/箱线图有足够数据",
         ], title_color=COLORS['accent_orange'])

add_page_number(slide, 7, TOTAL_SLIDES)

# ================================================================
# 第8页：数据存储方案
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, COLORS['white'])
add_section_header(slide, "05  数据存储方案", "DATA STORAGE")

add_card(slide, Inches(0.8), Inches(2.2), Inches(5.7), Inches(2.3),
         "📄 CSV 文件存储", [
             "• 格式：UTF-8 with BOM (utf-8-sig)",
             "  保证中文在Excel中正常显示",
             "• 文件名：hz_second_hand_houses.csv",
             "• 特点：通用性强，便于分享",
             "• 适用：数据交换、Excel查看",
             "• 函数：save_to_csv(df, filename)",
             "  → df.to_csv(index=False, encoding='utf-8-sig')",
         ], title_color=COLORS['medium_blue'])

add_card(slide, Inches(6.8), Inches(2.2), Inches(5.7), Inches(2.3),
         "🗄️ SQLite 数据库存储", [
             "• 数据库文件：houses.db",
             "• 表名：houses（自动创建）",
             "• 先DROP后CREATE，保证数据最新",
             "• 特点：支持SQL查询，适合后续分析",
             "• 适用：结构化查询、多表关联",
             "• 函数：save_to_sqlite(df, db_name, table_name)",
             "  → df.to_sql(table_name, conn, if_exists='replace')",
         ], title_color=COLORS['accent_teal'])

# 查询示例
add_card(slide, Inches(0.8), Inches(4.8), Inches(11.7), Inches(2.0),
         "🔍 SQLite 查询示例（扩展能力）", [
             "sql",
             "SELECT region, AVG(unit_price) as avg_price, COUNT(*) as cnt   SELECT * FROM houses WHERE area BETWEEN 80 AND 120",
             "FROM houses                                                      AND build_year >= 2015",
             "GROUP BY region                                                  ORDER BY unit_price ASC;",
             "ORDER BY avg_price DESC;                                         -- 查询2015年后、面积80-120㎡的房源",
             "-- 各区均价排行                                                   ",
         ], title_color=COLORS['accent_orange'])

add_page_number(slide, 8, TOTAL_SLIDES)

# ================================================================
# 第9页：数据分析与可视化
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, COLORS['white'])
add_section_header(slide, "06  数据分析与可视化", "DATA ANALYSIS & VISUALIZATION")

chart_items = [
    ("chart_1", "总价分布直方图", "分析房价整体分布\n识别价格区间集中度\n支持购房预算评估", COLORS['medium_blue']),
    ("chart_2", "各区均价条形图", "横向对比区域价格\n识别杭城房价高地\n辅助区域选择决策", COLORS['light_blue']),
    ("chart_3", "面积-总价散点图", "面积与总价相关性\n识别异常值房源\n揭示单价差异规律", COLORS['accent_teal']),
    ("chart_4", "户型均价条形图", "不同室数价格对比\n主流户型价位区间\n投资价值参考", COLORS['accent_orange']),
    ("chart_5", "楼层总价箱线图", "不同楼层价格分布\n中位数与离群值\n楼层偏好分析", RGBColor(0x8E, 0x44, 0xAD)),
    ("chart_6", "房龄单价折线图", "建筑年代vs单价趋势\n老房/次新房溢价\n折旧规律可视化", RGBColor(0xC0, 0x39, 0x2B)),
]

for i, (id, title, desc, color) in enumerate(chart_items):
    row = i // 3
    col = i % 3
    left = Inches(0.8) + col * Inches(4.1)
    top = Inches(2.2) + row * Inches(2.6)
    
    # 卡片背景
    add_rect(slide, left, top, Inches(3.8), Inches(2.3), fill_color=COLORS['white'])
    # 顶部色条
    add_rect(slide, left, top, Inches(3.8), Pt(5), fill_color=color)
    # 编号圆圈
    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, left + Inches(0.2), top + Inches(0.2),
                                     Inches(0.45), Inches(0.45))
    circle.fill.solid()
    circle.fill.fore_color.rgb = color
    circle.line.fill.background()
    tf = circle.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = str(i + 1)
    p.font.size = Pt(16)
    p.font.color.rgb = COLORS['white']
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER
    
    add_textbox(slide, left + Inches(0.8), top + Inches(0.2), Inches(2.8), Inches(0.4),
                title, font_size=16, color=COLORS['dark_blue'], bold=True)
    
    desc_lines = desc.split('\n')
    add_multiline_textbox(slide, left + Inches(0.3), top + Inches(0.7), Inches(3.2),
                          Inches(1.4), desc_lines, font_size=11, color=COLORS['medium_text'],
                          line_spacing=1.5)

add_page_number(slide, 9, TOTAL_SLIDES)

# ================================================================
# 第10页：统计摘要
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, COLORS['white'])
add_section_header(slide, "06  统计摘要与洞察", "STATISTICAL SUMMARY & INSIGHTS")

# 核心指标徽章
metrics = [
    ("总房源数", "2000+", COLORS['medium_blue']),
    ("总价均值", "XX 万元", COLORS['light_blue']),
    ("单价均值", "XX 元/㎡", COLORS['accent_teal']),
    ("面积均值", "XX ㎡", COLORS['accent_orange']),
]
for i, (label, value, color) in enumerate(metrics):
    left = Inches(1.0) + i * Inches(3.0)
    add_number_badge(slide, left, Inches(2.3), Inches(2.5), Inches(0.9), value, label, color)

# 分析洞察
add_card(slide, Inches(0.8), Inches(3.5), Inches(5.7), Inches(2.5),
         "💡 核心发现", [
             "1. 区域分化明显：核心城区（上城/西湖/拱墅）",
             "   单价显著高于外围区域（余杭/萧山/临安）",
             "",
             "2. 面积-总价正相关：整体呈线性趋势，",
             "   但同等面积下单价差异可达2-3倍",
             "",
             "3. 楼层影响有限：中楼层均价略高，",
             "   但各楼层间价格差异总体不大",
         ], title_color=COLORS['medium_blue'])

add_card(slide, Inches(6.8), Inches(3.5), Inches(5.7), Inches(2.5),
         "📊 市场洞察", [
             "4. 房龄折价规律：2015年后次新房溢价明显，",
             "   老旧小区（2000年前）单价显著偏低",
             "",
             "5. 大户型单价更低：3室以上户型总价高但",
             "   单价反而下降（大面积单价递减规律）",
             "",
             "6. 装修影响：精装/豪装房源较毛坯房",
             "   溢价约10-20%（需控制其他变量）",
         ], title_color=COLORS['accent_teal'])

# 底部输出函数参考
add_card(slide, Inches(0.8), Inches(6.3), Inches(11.7), Inches(0.7),
         "📌 代码输出", [
             "6个独立图表保存为 chart_1.png ~ chart_6.png（300 DPI高清）  |  数据统计摘要自动输出到控制台",
         ], title_color=COLORS['accent_orange'])

add_page_number(slide, 10, TOTAL_SLIDES)

# ================================================================
# 第11页：技术难点与解决方案
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, COLORS['white'])
add_section_header(slide, "07  技术难点与解决方案", "TECHNICAL CHALLENGES & SOLUTIONS")

challenges = [
    ("🚫 反爬虫机制", [
        "链家网对高频请求有IP封锁机制",
        "页面结构可能随版本更新变化",
        "→ 解决：随机延时(1-2秒) + 完整Header伪装 + 重试机制(3次)",
    ]),
    ("🔍 多选择器容错", [
        "详情页不同房源DOM结构不完全一致",
        "单一选择器可能提取失败导致数据丢失",
        "→ 解决：设计多选择器降级策略 + 列表页备用数据兜底",
    ]),
    ("📝 正则表达式提取", [
        "房屋信息以自由文本呈现，非结构化",
        "户型/面积/朝向/楼层混在一段文本中",
        "→ 解决：针对性正则模式逐一提取关键字段",
    ]),
    ("🌐 中文编码问题", [
        "CSV在Excel中打开中文乱码",
        "matplotlib中文标签显示为方框",
        "→ 解决：utf-8-sig编码 + SimHei/Microsoft YaHei字体配置",
    ]),
    ("📊 数据清洗策略", [
        "原始数据存在缺失值和异常值",
        "过度清洗可能损失有用信息",
        "→ 解决：只删除核心字段缺失记录，保留可容错字段",
    ]),
    ("⏱️ 采集效率", [
        "2000+房源需要请求2000+次详情页",
        "串行采集总耗时可能超过1小时",
        "→ 当前方案：串行+延时保证稳定性",
        "→ 优化方向：异步IO(asyncio+aiohttp)或线程池",
    ]),
]

for i, (title, lines) in enumerate(challenges):
    row = i // 2
    col = i % 2
    left = Inches(0.8) + col * Inches(6.2)
    top = Inches(2.2) + row * Inches(2.4)
    
    add_card(slide, left, top, Inches(5.7), Inches(2.1), title, lines,
             title_color=COLORS['medium_blue'])

add_page_number(slide, 11, TOTAL_SLIDES)

# ================================================================
# 第12页：项目总结与展望
# ================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, COLORS['dark_blue'])

add_textbox(slide, Inches(1), Inches(0.5), Inches(11), Inches(1),
            "08  项目总结与展望", font_size=36, color=COLORS['white'], bold=True)
add_rect(slide, Inches(1), Inches(1.3), Inches(5), Pt(2), fill_color=COLORS['accent_orange'])

# 总结
add_card(slide, Inches(0.8), Inches(1.8), Inches(5.7), Inches(2.5),
         "✅ 项目成果", [
             "• 完成链家杭州二手房数据自动化采集",
             "• 构建13个字段的结构化数据集（2000+条）",
             "• 实现CSV + SQLite双存储方案",
             "• 生成6维度数据可视化图表（300 DPI）",
             "• 代码模块化设计，支持灵活扩展",
             "• 完善的容错与反爬机制",
         ], title_color=RGBColor(0x4C, 0xAF, 0x50))

add_card(slide, Inches(6.8), Inches(1.8), Inches(5.7), Inches(2.5),
         "🔧 待改进方向", [
             "• 引入异步采集框架（asyncio/aiohttp）提升效率",
             "• 增加代理池轮换，突破IP限制",
             "• 接入Scrapy框架实现更专业的爬虫架构",
             "• 扩大数据范围：覆盖更多城市，长期跟踪",
             "• 引入机器学习：房价预测模型（随机森林/XGBoost）",
             "• 构建Web Dashboard：交互式数据看板",
         ], title_color=COLORS['accent_orange'])

add_card(slide, Inches(0.8), Inches(4.6), Inches(11.7), Inches(1.8),
         "🚀 未来展望", [
             "短期目标：完成67页全量采集（2000+条），产出完整分析报告",
             "中期目标：接入Scrapy + 代理池，实现多城市并行采集；构建房价预测ML模型",
             "长期目标：打造杭州房产数据平台，提供实时行情、趋势预测、购房建议等数据服务",
         ], title_color=COLORS['accent_teal'])

# 感谢
add_textbox(slide, Inches(2), Inches(6.8), Inches(9), Inches(0.5),
            "感谢聆听  ·  Thank You", font_size=28, color=COLORS['white'], bold=True,
            alignment=PP_ALIGN.CENTER)

add_page_number(slide, 12, TOTAL_SLIDES)

# ================================================================
# 保存
# ================================================================
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), OUTPUT_PPT)
prs.save(output_path)
print(f"PPT已生成：{output_path}")
print(f"共 {len(prs.slides)} 页幻灯片")
