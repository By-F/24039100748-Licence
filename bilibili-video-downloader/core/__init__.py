# -*- coding: utf-8 -*-
"""
核心功能模块
包含B站API封装、视频下载器、播放列表管理等功能
"""

from core.bilibili_api import BilibiliAPI
from core.video_downloader import VideoDownloader
from core.playlist_manager import PlaylistManager

__all__ = ['BilibiliAPI', 'VideoDownloader', 'PlaylistManager']