# -*- coding: utf-8 -*-
"""
B站API接口封装类
提供视频搜索、获取视频信息等功能
"""

import requests
from bs4 import BeautifulSoup
import time
import json
from utils.log_utils import LogUtils
from utils.file_utils import FileUtils
import config


class BilibiliAPI:
    """B站API接口封装类"""
    
    def __init__(self):
        """
        初始化B站API客户端
        配置请求头和基础参数
        """
        # 初始化日志
        self.logger = LogUtils.get_logger()
        
        # 设置请求头，模拟浏览器行为
        # User-Agent：告诉服务器我们是什么浏览器
        # Referer：告诉服务器我们从哪个页面来的，这对B站很重要
        self.headers = {
            'User-Agent': config.USER_AGENT,
            'Referer': config.BILIBILI_WEB_BASE,
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
        }
        
        # 请求会话（Session）
        # Session可以保持连接，提高多次请求的效率
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
        # 上次请求时间，用于控制请求频率
        self.last_request_time = 0
        
        # 请求间隔（秒），避免频繁请求被封禁
        self.request_interval = 1
    
    def _make_request(self, url, params=None):
        """
        发送HTTP请求的内部方法
        
        参数:
            url (str): 请求URL
            params (dict): 请求参数
            
        返回:
            dict: 解析后的JSON数据
        """
        try:
            # 控制请求频率，避免太快被封禁
            current_time = time.time()
            time_since_last_request = current_time - self.last_request_time
            
            if time_since_last_request < self.request_interval:
                time.sleep(self.request_interval - time_since_last_request)
            
            # 发送GET请求
            response = self.session.get(url, params=params, timeout=config.REQUEST_TIMEOUT)
            
            # 更新上次请求时间
            self.last_request_time = time.time()
            
            # 检查响应状态码
            # 200表示请求成功
            if response.status_code != 200:
                self.logger.error(f"请求失败，状态码: {response.status_code}")
                return None
            
            # 解析JSON响应
            data = response.json()
            
            # 检查B站API返回的code
            # code=0表示成功，其他值表示错误
            if data.get('code') != 0:
                self.logger.error(f"B站API返回错误: {data.get('message')}")
                return None
            
            return data.get('data')
            
        except requests.exceptions.Timeout:
            self.logger.error("请求超时")
            return None
        except requests.exceptions.RequestException as e:
            self.logger.error(f"请求异常: {str(e)}")
            return None
        except json.JSONDecodeError as e:
            self.logger.error(f"JSON解析失败: {str(e)}")
            return None
        except Exception as e:
            self.logger.error(f"未知错误: {str(e)}")
            return None
    
    def search_videos(self, keyword, page=1, page_size=None):
        """
        搜索B站视频
        
        参数:
            keyword (str): 搜索关键词
            page (int): 页码，默认为1
            page_size (int): 每页数量，默认使用配置文件中的值
            
        返回:
            list: 视频信息列表，每个元素包含视频的基本信息
                  如果失败返回None
        """
        # 如果没有指定每页数量，使用配置文件中的默认值
        if page_size is None:
            page_size = config.SEARCH_PAGE_SIZE
        
        self.logger.info(f"搜索视频: 关键词={keyword}, 页码={page}")
        
        try:
            # 设置搜索参数
            params = {
                'keyword': keyword,           # 搜索关键词
                'page': page,                 # 页码
                'search_type': 'video',       # 搜索类型：视频
                'page_size': page_size        # 每页数量
            }
            
            # 发送搜索请求
            data = self._make_request(config.SEARCH_API, params=params)
            
            if not data:
                return None
            
            # 从返回数据中提取视频结果
            # B站搜索API返回的数据结构中，视频结果在result字段下的video字段中
            result = data.get('result', {})
            video_list = result.get('video', [])
            
            # 解析视频信息
            videos = []
            for item in video_list:
                video_info = self._parse_video_info(item)
                if video_info:
                    videos.append(video_info)
            
            self.logger.info(f"搜索完成，找到 {len(videos)} 个视频")
            
            return videos
            
        except Exception as e:
            self.logger.error(f"搜索视频失败: {str(e)}")
            return None
    
    def _parse_video_info(self, video_data):
        """
        解析视频信息
        
        参数:
            video_data (dict): 从API返回的视频原始数据
            
        返回:
            dict: 解析后的视频信息
        """
        try:
            # 提取视频基本信息
            video_info = {
                'bvid': video_data.get('bvid', ''),              # BV号（视频唯一标识）
                'title': video_data.get('title', '').replace('<em class="keyword">', '').replace('</em>', ''),  # 标题
                'author': video_data.get('author', ''),          # 作者
                'mid': video_data.get('mid', ''),                # 作者ID
                'duration': video_data.get('duration', ''),      # 时长（格式："MM:SS"）
                'view': video_data.get('play', 0),               # 播放量
                'danmaku': video_data.get('video_review', 0),    # 弹幕数
                'comment': video_data.get('review', 0),          # 评论数
                'favorite': video_data.get('favorites', 0),      # 收藏数
                'description': video_data.get('description', ''),# 简介
                'pic': video_data.get('pic', ''),                # 封面图片URL
                'pubdate': video_data.get('pubdate', 0),         # 发布时间（时间戳）
            }
            
            # 格式化视频时长
            # 将"MM:SS"或"HH:MM:SS"格式转换为更友好的显示
            duration_str = video_info['duration']
            parts = duration_str.split(':')
            
            if len(parts) == 2:
                # 格式：MM:SS
                minutes = int(parts[0])
                seconds = int(parts[1])
                video_info['duration_formatted'] = f"{minutes}:{seconds:02d}"
            elif len(parts) == 3:
                # 格式：HH:MM:SS
                hours = int(parts[0])
                minutes = int(parts[1])
                seconds = int(parts[2])
                if hours > 0:
                    video_info['duration_formatted'] = f"{hours}:{minutes:02d}:{seconds:02d}"
                else:
                    video_info['duration_formatted'] = f"{minutes}:{seconds:02d}"
            else:
                video_info['duration_formatted'] = duration_str
            
            # 格式化发布时间
            if video_info['pubdate']:
                from datetime import datetime
                pub_time = datetime.fromtimestamp(video_info['pubdate'])
                video_info['pubdate_formatted'] = pub_time.strftime('%Y-%m-%d %H:%M:%S')
            else:
                video_info['pubdate_formatted'] = '未知'
            
            # 格式化数值（播放量、评论数等）
            video_info['view_formatted'] = self._format_number(video_info['view'])
            video_info['danmaku_formatted'] = self._format_number(video_info['danmaku'])
            video_info['comment_formatted'] = self._format_number(video_info['comment'])
            video_info['favorite_formatted'] = self._format_number(video_info['favorite'])
            
            return video_info
            
        except Exception as e:
            self.logger.error(f"解析视频信息失败: {str(e)}")
            return None
    
    def _format_number(self, num):
        """
        格式化数字显示（例如：12345 -> 1.2万）
        
        参数:
            num (int): 原始数字
            
        返回:
            str: 格式化后的字符串
        """
        if num < 10000:
            return str(num)
        elif num < 100000000:
            return f"{num / 10000:.1f}万"
        else:
            return f"{num / 100000000:.1f}亿"
    
    def get_video_detail(self, bvid):
        """
        获取视频详细信息
        
        参数:
            bvid (str): 视频BV号
            
        返回:
            dict: 视频详细信息，如果失败返回None
        """
        self.logger.info(f"获取视频详情: BV号={bvid}")
        
        try:
            # 设置获取视频详情的参数
            params = {
                'bvid': bvid
            }
            
            # 发送请求
            data = self._make_request(config.VIDEO_INFO_API, params=params)
            
            if not data:
                return None
            
            # 提取视频基本信息
            video_data = data
            
            # 解析详细信息
            detail_info = {
                'bvid': video_data.get('bvid', ''),
                'aid': video_data.get('aid', ''),                # AV号（视频ID）
                'title': video_data.get('title', ''),
                'desc': video_data.get('desc', ''),              # 视频简介
                'pic': video_data.get('pic', ''),                # 封面图片
                'pubdate': video_data.get('pubdate', 0),         # 发布时间
                'duration': video_data.get('duration', 0),       # 视频时长（秒）
                'owner': video_data.get('owner', {}),            # 视频作者信息
                'stat': video_data.get('stat', {}),              # 视频统计数据
                'pages': video_data.get('pages', []),            # 视频分P信息
                'cid': ''                                         # 视频CID（用于获取播放地址）
            }
            
            # 获取第一个分P的CID（如果有多P）
            if detail_info['pages']:
                detail_info['cid'] = detail_info['pages'][0].get('cid', '')
            
            # 格式化作者信息
            owner = detail_info['owner']
            detail_info['author'] = owner.get('name', '')
            detail_info['author_face'] = owner.get('face', '')
            detail_info['mid'] = owner.get('mid', '')
            
            # 格式化统计数据
            stat = detail_info['stat']
            detail_info['view'] = stat.get('view', 0)
            detail_info['danmaku'] = stat.get('danmaku', 0)
            detail_info['reply'] = stat.get('reply', 0)
            detail_info['favorite'] = stat.get('favorite', 0)
            detail_info['coin'] = stat.get('coin', 0)
            detail_info['share'] = stat.get('share', 0)
            detail_info['like'] = stat.get('like', 0)
            
            # 格式化时长（将秒转换为HH:MM:SS格式）
            duration_seconds = detail_info['duration']
            hours = duration_seconds // 3600
            minutes = (duration_seconds % 3600) // 60
            seconds = duration_seconds % 60
            
            if hours > 0:
                detail_info['duration_formatted'] = f"{hours}:{minutes:02d}:{seconds:02d}"
            else:
                detail_info['duration_formatted'] = f"{minutes}:{seconds:02d}"
            
            # 格式化发布时间
            if detail_info['pubdate']:
                from datetime import datetime
                pub_time = datetime.fromtimestamp(detail_info['pubdate'])
                detail_info['pubdate_formatted'] = pub_time.strftime('%Y-%m-%d %H:%M:%S')
            else:
                detail_info['pubdate_formatted'] = '未知'
            
            # 格式化数值统计
            detail_info['view_formatted'] = self._format_number(detail_info['view'])
            detail_info['danmaku_formatted'] = self._format_number(detail_info['danmaku'])
            detail_info['reply_formatted'] = self._format_number(detail_info['reply'])
            detail_info['favorite_formatted'] = self._format_number(detail_info['favorite'])
            detail_info['like_formatted'] = self._format_number(detail_info['like'])
            
            self.logger.info(f"视频详情获取成功: {detail_info['title']}")
            
            return detail_info
            
        except Exception as e:
            self.logger.error(f"获取视频详情失败: {str(e)}")
            return None
    
    def get_video_play_url(self, bvid, quality=None):
        """
        获取视频播放URL（下载地址）
        
        ⚠️ 注意：B站的视频下载地址需要从网页中解析，直接访问API可能被限制
        这个方法是一个简化版本，实际使用时可能需要更复杂的处理
        
        参数:
            bvid (str): 视频BV号
            quality (int): 视频清晰度，默认使用配置文件中的默认值
            
        返回:
            str: 视频下载URL，如果失败返回None
        """
        if quality is None:
            quality = config.DEFAULT_QUALITY
        
        self.logger.info(f"获取视频播放URL: BV号={bvid}, 清晰度={quality}")
        
        try:
            # 先获取视频详情以获得cid
            video_detail = self.get_video_detail(bvid)
            
            if not video_detail:
                return None
            
            cid = video_detail['cid']
            
            # 构建播放页面URL
            play_url = f"{config.BILIBILI_WEB_BASE}/video/{bvid}"
            
            # 获取视频播放页面HTML
            response = self.session.get(play_url, timeout=config.REQUEST_TIMEOUT)
            
            if response.status_code != 200:
                self.logger.error("获取视频页面失败")
                return None
            
            # 解析HTML，提取视频播放地址
            # 实际上B站的视频地址是动态加载的，这里只是一个简化示例
            # 完整的实现需要更复杂的处理，可能涉及破解B站的加密算法
            
            self.logger.warning("获取视频播放URL功能需要更复杂的实现")
            self.logger.warning("建议使用第三方库如you-get或bilili来下载B站视频")
            
            return None
            
        except Exception as e:
            self.logger.error(f"获取视频播放URL失败: {str(e)}")
            return None
    
    def close(self):
        """
        关闭API客户端，释放资源
        """
        try:
            self.session.close()
            self.logger.info("API客户端已关闭")
        except Exception as e:
            self.logger.error(f"关闭API客户端失败: {str(e)}")