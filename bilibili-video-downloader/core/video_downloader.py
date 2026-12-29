# -*- coding: utf-8 -*-
"""
视频下载器模块
使用yt-dlp库实现B站视频下载、断点续传、进度跟踪等功能
"""

import os
import time
import threading
from utils.log_utils import LogUtils
from utils.file_utils import FileUtils
import config

try:
    import yt_dlp
    YTDLP_AVAILABLE = True
except ImportError:
    YTDLP_AVAILABLE = False


class VideoDownloader:
    """视频下载器类，使用yt-dlp实现B站视频下载"""
    
    def __init__(self):
        """
        初始化视频下载器
        """
        # 初始化日志
        self.logger = LogUtils.get_logger()
        
        # 检查yt-dlp是否可用
        if not YTDLP_AVAILABLE:
            self.logger.error("yt-dlp库未安装，无法使用下载功能")
            self.logger.error("请运行: pip install yt-dlp")
        
        # 当前下载任务
        self.current_download = None
        
        # 下载状态
        self.is_downloading = False
        self.is_paused = False
        self.is_cancelled = False
        
        # 下载进度回调函数
        self.progress_callback = None
        
        # 下载统计信息
        self.downloaded_size = 0
        self.total_size = 0
        self.download_speed = 0
        self.download_time = 0
    
    def download_video(self, url, save_path, filename=None, callback=None):
        """
        使用yt-dlp下载B站视频
        
        参数:
            url (str): 视频URL（B站页面链接或BV号）
            save_path (str): 保存路径
            filename (str): 文件名，如果为None则从视频标题自动生成
            callback (function): 进度回调函数，参数为(当前大小, 总大小, 速度)
            
        返回:
            bool: 下载是否成功
        """
        # 检查yt-dlp是否可用
        if not YTDLP_AVAILABLE:
            self.logger.error("yt-dlp库未安装，无法下载视频")
            return False
        
        self.logger.info(f"开始下载视频: URL={url}, 保存路径={save_path}")
        
        try:
            # 如果正在下载其他视频，先取消
            if self.is_downloading:
                self.cancel_download()
                time.sleep(0.5)  # 等待取消完成
            
            # 初始化下载状态
            self.is_downloading = True
            self.is_paused = False
            self.is_cancelled = False
            self.downloaded_size = 0
            self.download_time = 0
            
            # 设置进度回调
            self.progress_callback = callback
            
            # 确保保存目录存在
            FileUtils.ensure_dir(save_path)
            
            # 确定文件名
            if filename is None:
                # 从视频标题自动生成文件名
                filename = '%(title)s.%(ext)s'
            else:
                # 清理文件名
                filename = FileUtils.sanitize_filename(filename)
                # 如果文件名没有扩展名，自动添加
                if not os.path.splitext(filename)[1]:
                    filename += '.%(ext)s'
            
            # 创建yt-dlp配置
            ydl_opts = {
                # 输出文件名模板
                'outtmpl': os.path.join(save_path, filename),
                
                # 选择最佳质量
                'format': 'bestvideo+bestaudio/best',
                
                # 合并视频和音频
                'merge_output_format': 'mp4',
                
                # 下载进度回调
                'progress_hooks': [self._yt_dlp_progress_hook],
                
                # 保留缓存文件用于调试
                'keepvideo': False,
                
                # 使用代理（如果需要）
                # 'proxy': 'http://127.0.0.1:7890',
                
                # 用户代理
                'user_agent': config.USER_AGENT,
                
                # 引用来源
                'referer': config.BILIBILI_WEB_BASE,
                
                # 忽略错误
                'ignoreerrors': False,
                
                # 不使用时间戳
                'no_timestamps': False,
                
                # 下载视频元数据
                'writedescription': False,
                'writeinfojson': False,
                'writeannotations': False,
                'writesubtitles': False,
                'writeautomaticsub': False,
            }
            
            # 计时开始
            start_time = time.time()
            
            # 使用yt-dlp下载
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # 如果是BV号，转换为完整URL
                if url.startswith('BV'):
                    url = f"{config.BILIBILI_WEB_BASE}/video/{url}"
                
                print(f"下载URL: {url}")
                
                # 检查是否取消
                if self.is_cancelled:
                    self.logger.info("下载已取消")
                    self.is_downloading = False
                    return False
                
                # 执行下载
                ydl.download([url])
            
            # 下载完成
            self.is_downloading = False
            self.download_time = time.time() - start_time
            
            self.logger.info(f"下载完成，耗时: {self.download_time:.2f}秒")
            
            return True
            
        except Exception as e:
            self.logger.error(f"下载失败: {str(e)}")
            self.is_downloading = False
            return False
    
    def _yt_dlp_progress_hook(self, d):
        """
        yt-dlp进度回调函数
        
        参数:
            d (dict): yt-dlp返回的进度字典
        """
        try:
            if d['status'] == 'downloading':
                # 从字典中获取进度信息
                total_bytes = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
                downloaded_bytes = d.get('downloaded_bytes', 0)
                
                # 更新下载大小
                self.downloaded_size = downloaded_bytes
                
                # 如果能获取总大小
                if total_bytes:
                    self.total_size = total_bytes
                
                # 计算下载速度（字节/秒）
                speed = d.get('speed', 0)
                if speed:
                    self.download_speed = speed
                else:
                    # 手动计算速度
                    elapsed_time = d.get('elapsed', 1)
                    if elapsed_time > 0:
                        self.download_speed = downloaded_bytes / elapsed_time
                
                # 调用回调函数
                if self.progress_callback:
                    self.progress_callback(downloaded_bytes, self.total_size, self.download_speed)
                
                # 记录详细日志（可选）
                if self.downloaded_size % 10 * 1024 * 1024 == 0:  # 每10MB记录一次
                    progress_percent = (downloaded_bytes / total_bytes * 100) if total_bytes > 0 else 0
                    self.logger.info(f"下载进度: {progress_percent:.1f}%, 速度: {self.download_speed / 1024 / 1024:.2f} MB/s")
            
            elif d['status'] == 'finished':
                self.logger.info("下载完成，开始合并视频和音频...")
                # 获取最终文件大小
                self.downloaded_size = d.get('total_bytes', self.downloaded_size)
                self.total_size = self.downloaded_size
            
            elif d['status'] == 'error':
                self.logger.error(f"下载错误: {d.get('error', '未知错误')}")
            
            # 检查是否取消
            if self.is_cancelled:
                self.logger.info("下载被用户取消")
        
        except Exception as e:
            self.logger.error(f"进度回调异常: {str(e)}")
    
    def pause_download(self):
        """
        暂停下载
        """
        if self.is_downloading and not self.is_paused:
            self.is_paused = True
            self.logger.info("下载已暂停")
    
    def resume_download(self):
        """
        恢复下载
        """
        if self.is_downloading and self.is_paused:
            self.is_paused = False
            self.logger.info("下载已恢复")
    
    def cancel_download(self):
        """
        取消下载
        """
        if self.is_downloading:
            self.is_cancelled = True
            self.logger.info("正在取消下载...")
    
    def get_download_progress(self):
        """
        获取下载进度信息
        
        返回:
            dict: 包含下载进度信息的字典
                  {
                      'is_downloading': bool,      # 是否正在下载
                      'is_paused': bool,          # 是否暂停
                      'downloaded_size': int,     # 已下载大小（字节）
                      'total_size': int,          # 总大小（字节）
                      'download_speed': float,    # 下载速度（字节/秒）
                      'progress_percent': float,  # 进度百分比（0-100）
                      'remaining_time': int       # 剩余时间（秒）
                  }
        """
        # 计算进度百分比
        if self.total_size > 0:
            progress_percent = (self.downloaded_size / self.total_size) * 100
        else:
            progress_percent = 0
        
        # 计算剩余时间
        if self.download_speed > 0 and self.total_size > 0:
            remaining_size = self.total_size - self.downloaded_size
            remaining_time = int(remaining_size / self.download_speed)
        else:
            remaining_time = 0
        
        return {
            'is_downloading': self.is_downloading,
            'is_paused': self.is_paused,
            'downloaded_size': self.downloaded_size,
            'total_size': self.total_size,
            'download_speed': self.download_speed,
            'progress_percent': progress_percent,
            'remaining_time': remaining_time
        }
    
    def download_with_retry(self, url, save_path, filename=None, callback=None, max_retry=None):
        """
        带重试机制的下载
        
        参数:
            url (str): 视频下载URL
            save_path (str): 保存路径
            filename (str): 文件名
            callback (function): 进度回调函数
            max_retry (int): 最大重试次数，None表示使用配置文件中的值
            
        返回:
            bool: 下载是否成功
        """
        if max_retry is None:
            max_retry = config.MAX_RETRY
        
        retry_count = 0
        success = False
        
        while retry_count < max_retry and not success:
            if retry_count > 0:
                self.logger.info(f"重试第 {retry_count} 次...")
                time.sleep(2)  # 等待一段时间再重试
            
            success = self.download_video(url, save_path, filename, callback)
            
            if not success and not self.is_cancelled:
                retry_count += 1
        
        if not success and not self.is_cancelled:
            self.logger.error(f"下载失败，已重试 {retry_count} 次")
        
        return success