# -*- coding: utf-8 -*-
"""
B站视频下载器 - 配置文件
本文件包含了应用的所有配置参数，包括API地址、下载设置、播放列表配置等
"""

# ==================== 应用基础信息 ====================
# 应用名称
APP_NAME = "B站视频下载器"

# 应用版本
APP_VERSION = "1.0.0"

# ==================== B站API配置 ====================
# B站API基础地址
BILIBILI_API_BASE = "https://api.bilibili.com"

# B站网站基础地址
BILIBILI_WEB_BASE = "https://www.bilibili.com"

# 搜索API地址
SEARCH_API = f"{BILIBILI_API_BASE}/x/web-interface/search/all"

# 视频信息API地址
VIDEO_INFO_API = f"{BILIBILI_API_BASE}/x/web-interface/view"

# ==================== 下载配置 ====================
# 默认下载目录（相对于程序运行目录）
DOWNLOAD_DIR = "downloads"

# 最大重试次数（当下载失败时自动重试的次数）
MAX_RETRY = 3

# 下载块大小（每次下载的数据块大小，单位：字节）
# 1MB = 1024 * 1024 = 1048576字节
CHUNK_SIZE = 1024 * 1024

# 默认视频清晰度
# 116: 高清1080P+, 112: 高清1080P+, 80: 高清1080P, 64: 高清720P, 32: 清晰480P, 16: 流畅360P
DEFAULT_QUALITY = 64

# 支持的视频清晰度选项
QUALITY_OPTIONS = {
    "高清1080P+": 116,
    "高清1080P": 80,
    "高清720P": 64,
    "清晰480P": 32,
    "流畅360P": 16
}

# 请求超时时间（单位：秒）
REQUEST_TIMEOUT = 30

# ==================== 播放列表配置 ====================
# 播放列表数据文件（用于存储播放列表信息）
PLAYLIST_DATA_FILE = "playlist_data.json"

# ==================== 日志配置 ====================
# 日志文件路径
LOG_FILE = "app.log"

# 日志级别（DEBUG, INFO, WARNING, ERROR, CRITICAL）
LOG_LEVEL = "INFO"

# 日志格式
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# 日志日期格式
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# ==================== 界面配置 ====================
# 窗口标题
WINDOW_TITLE = f"{APP_NAME} v{APP_VERSION}"

# 窗口默认大小（宽度, 高度）
WINDOW_SIZE = (1200, 800)

# 搜索结果每页显示数量
SEARCH_PAGE_SIZE = 20

# ==================== 用户代理（User-Agent） ====================
# 模拟浏览器的User-Agent，避免被B站识别为爬虫
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"

# ==================== 其他配置 ====================
# 是否保存下载历史
SAVE_DOWNLOAD_HISTORY = True

# 下载历史文件
DOWNLOAD_HISTORY_FILE = "download_history.json"

# 是否在下载完成后自动打开文件
AUTO_OPEN_AFTER_DOWNLOAD = False