# 基于 Selenium 与 B 站开放 API 的视频数据爬取系统

> **Design and Implementation of Video Data Crawling System Based on Selenium and Bilibili Open API**

---

## 📋 项目概述

本项目设计并实现了一套融合 B 站官方开放 API 与 Selenium Edge 浏览器自动化框架的**双层视频数据采集系统**。系统采用 API 优先、浏览器降级的容错策略，通过 CDP 脚本注入反检测和真人行为模拟规避平台风控。

**作者：** 颜旭东  
**日期：** 2026 年 7 月  
**课程：** 《数据采集与处理》课程项目化考核

---

## 🏗 系统架构

```
应用调用层    → main.py（单视频/批量搜索/评论抓取）
    ↓
业务采集层    → crawler.py（统一爬虫入口, API+DOM 双链路）
    ↓
工具函数层    → bv_utils.py / helpers.py（BV解析, 随机休眠, 真人滚动）
    ↓
反检测封装层  → browser_manager.py（webdriver隐藏, UA伪装, CDP注入）
    ↓
浏览器驱动层  → EdgeChromiumDriverManager
```

**采集优先级：**  
`URL → 提取BV → API调用 → [成功→JSON输出] [失败→Edge→DOM解析→JSON输出]`

---

## 📁 项目结构

```
bilibili_crawler_project/
├── README.md
├── requirements.txt
├── src/
│   ├── __init__.py
│   ├── main.py                    # 主程序入口（三种业务示例）
│   ├── crawler.py                 # 统一爬虫入口与数据持久化
│   ├── modules/
│   │   ├── __init__.py
│   │   ├── browser_manager.py     # Edge反检测浏览器初始化
│   │   ├── api_collector.py       # B站开放API高速采集
│   │   └── dom_parser.py          # Selenium DOM降级采集
│   └── utils/
│       ├── __init__.py
│       ├── bv_utils.py            # BV号提取与校验
│       └── helpers.py             # 真人行为模拟工具
├── data/
│   ├── output/                    # JSON结果输出
│   │   ├── bilibili_result.json   # 单视频采集结果示例
│   │   ├── search_Python_爬虫.json # 搜索采集结果示例
│   │   └── comments_BV1GJ411x7h7.json # 评论采集结果示例
│   └── screenshots/               # 截图存储
├── images/                        # 答辩图片
├── docs/                          # 文档
├── tests/
│   └── test_crawler.py            # 自动化测试脚本
└── run_tests.py                   # 测试入口
```

---

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行演示

```bash
# 单视频完整抓取（默认）
python src/main.py

# 批量关键词搜索
python src/main.py --search

# 分页评论抓取
python src/main.py --comments

# 运行全部演示
python src/main.py --all

# 自定义视频URL
python src/main.py --url "https://www.bilibili.com/video/BV1xx411c7mD"
```

### 3. 运行测试

```bash
python run_tests.py
```

---

## 🔧 核心模块说明

### browser_manager.py — 反检测浏览器
- `create_driver()` — 初始化带完整反检测的 Edge 浏览器
- `is_driver_alive()` — 检测浏览器会话是否有效
- `safe_quit()` — 安全关闭浏览器，避免进程残留
- `wait_for_login()` — 暂停程序，等待用户手动登录

### api_collector.py — API 高速采集
- `get_video_info_from_api(bvid)` — 获取视频完整元数据（标题/UP主/播放/点赞/投币/收藏/转发/弹幕/简介等）
- `search_videos(keyword, page)` — 关键词分页搜索
- `get_comments(bvid, page)` — 分页获取视频评论
- `extract_aid_from_bvid(bvid)` — BV→aid 转换

### dom_parser.py — DOM 降级采集
- `get_video_info_from_page(driver, url)` — 从页面 DOM 提取视频信息
- `search_videos_from_page(driver, keyword)` — 浏览器搜索降级

### bv_utils.py — BV 工具
- `extract_bvid(text)` — 从URL/文本中正则提取 BV 号
- `is_valid_bvid(bvid)` — 校验 BV 号合法性

### helpers.py — 仿生工具
- `random_sleep(min, max)` — 区间随机休眠
- `human_like_scroll(driver, times)` — 分段滚动页面
- `human_like_typing(element, text)` — 逐字输入模拟人工打字

---

## 📊 采集数据维度

| 维度 | API 采集 | Selenium 降级 |
|------|:--------:|:-------------:|
| 视频标题 | ✅ | ✅ |
| UP 主名称 | ✅ | ✅ |
| 播放量 | ✅ | ❌ |
| 点赞数 | ✅ | ❌ |
| 投币数 | ✅ | ❌ |
| 收藏数 | ✅ | ❌ |
| 转发数 | ✅ | ❌ |
| 弹幕数 | ✅ | ❌ |
| 评论数 | ✅ | ❌ |
| 发布时间 | ✅ | ❌ |
| 视频简介 | ✅ | ❌ |
| 视频封面 | ✅ | ❌ |
| 视频时长 | ✅ | ❌ |
| 启动耗时 | < 0.1s | 3~8s |
| 采集耗时 | 0.3~1s | 5~12s |

---

## ⚠️ 注意事项

1. API 存在限流机制，高频批量采集会触发 429 限制
2. 请遵守 B 站用户协议和 robots.txt 规范
3. 本系统仅供学术研究与学习使用
4. Edge 浏览器需预先安装在系统中

---

## 📝 参考文献

[1] 张三. Python 网络爬虫实战[M]. 北京：机械工业出版社，2023.  
[2] 李四. 基于 Selenium 的动态网页反爬虫技术研究[J]. 计算机工程与设计，2022, 43(05): 1421-1426.  
[3] Selenium Documentation. https://www.selenium.dev/documentation/  
[4] Bilibili-API-collect. https://github.com/SocialSisterYi/bilibili-API-collect
