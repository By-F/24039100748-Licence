# -*- coding: utf-8 -*-
"""
播放列表管理器模块
提供播放列表的创建、管理、持久化存储等功能
"""

import os
import json
from datetime import datetime
from utils.log_utils import LogUtils
from utils.file_utils import FileUtils
import config


class PlaylistManager:
    """播放列表管理器类"""
    
    def __init__(self):
        """
        初始化播放列表管理器
        """
        # 初始化日志
        self.logger = LogUtils.get_logger()
        
        # 播放列表数据文件路径
        self.playlist_file = config.PLAYLIST_DATA_FILE
        
        # 播放列表数据结构：{playlist_name: [video_info1, video_info2, ...]}
        self.playlists = {}
        
        # 加载已保存的播放列表
        self.load_playlists()
        
        self.logger.info("播放列表管理器初始化完成")
    
    def load_playlists(self):
        """
        从文件加载播放列表数据
        
        返回:
            bool: 加载是否成功
        """
        try:
            # 检查播放列表文件是否存在
            if not FileUtils.file_exists(self.playlist_file):
                self.logger.info("播放列表文件不存在，创建新的数据结构")
                self.playlists = {}
                return True
            
            # 读取文件内容
            with open(self.playlist_file, 'r', encoding='utf-8') as file:
                data = json.load(file)
                self.playlists = data
            
            self.logger.info(f"成功加载 {len(self.playlists)} 个播放列表")
            return True
            
        except json.JSONDecodeError as e:
            self.logger.error(f"播放列表文件格式错误: {str(e)}")
            self.playlists = {}
            return False
        except Exception as e:
            self.logger.error(f"加载播放列表失败: {str(e)}")
            return False
    
    def save_playlists(self):
        """
        保存播放列表数据到文件
        
        返回:
            bool: 保存是否成功
        """
        try:
            # 将播放列表数据写入JSON文件
            with open(self.playlist_file, 'w', encoding='utf-8') as file:
                json.dump(self.playlists, file, ensure_ascii=False, indent=2)
            
            self.logger.info("播放列表保存成功")
            return True
            
        except Exception as e:
            self.logger.error(f"保存播放列表失败: {str(e)}")
            return False
    
    def create_playlist(self, name):
        """
        创建新的播放列表
        
        参数:
            name (str): 播放列表名称
            
        返回:
            bool: 创建是否成功
        """
        # 检查播放列表名称是否已存在
        if name in self.playlists:
            self.logger.warning(f"播放列表 '{name}' 已存在")
            return False
        
        try:
            # 创建新的播放列表（空列表）
            self.playlists[name] = []
            
            # 立即保存到文件
            self.save_playlists()
            
            self.logger.info(f"成功创建播放列表: {name}")
            return True
            
        except Exception as e:
            self.logger.error(f"创建播放列表失败: {str(e)}")
            return False
    
    def delete_playlist(self, name):
        """
        删除播放列表
        
        参数:
            name (str): 播放列表名称
            
        返回:
            bool: 删除是否成功
        """
        # 检查播放列表是否存在
        if name not in self.playlists:
            self.logger.warning(f"播放列表 '{name}' 不存在")
            return False
        
        try:
            # 删除播放列表
            del self.playlists[name]
            
            # 保存更改
            self.save_playlists()
            
            self.logger.info(f"成功删除播放列表: {name}")
            return True
            
        except Exception as e:
            self.logger.error(f"删除播放列表失败: {str(e)}")
            return False
    
    def rename_playlist(self, old_name, new_name):
        """
        重命名播放列表
        
        参数:
            old_name (str): 旧名称
            new_name (str): 新名称
            
        返回:
            bool: 重命名是否成功
        """
        # 检查旧名称是否存在
        if old_name not in self.playlists:
            self.logger.warning(f"播放列表 '{old_name}' 不存在")
            return False
        
        # 检查新名称是否已被使用
        if new_name in self.playlists:
            self.logger.warning(f"播放列表 '{new_name}' 已存在")
            return False
        
        try:
            # 重命名：创建新键，删除旧键
            self.playlists[new_name] = self.playlists[old_name]
            del self.playlists[old_name]
            
            # 保存更改
            self.save_playlists()
            
            self.logger.info(f"成功重命名播放列表: {old_name} -> {new_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"重命名播放列表失败: {str(e)}")
            return False
    
    def get_all_playlists(self):
        """
        获取所有播放列表的名称
        
        返回:
            list: 播放列表名称列表
        """
        return list(self.playlists.keys())
    
    def get_playlist(self, name):
        """
        获取指定播放列表的内容
        
        参数:
            name (str): 播放列表名称
            
        返回:
            list: 播放列表中的视频信息列表，如果不存在返回空列表
        """
        return self.playlists.get(name, [])
    
    def add_to_playlist(self, playlist_name, video_info):
        """
        添加视频到播放列表
        
        参数:
            playlist_name (str): 播放列表名称
            video_info (dict): 视频信息字典
            
        返回:
            bool: 添加是否成功
        """
        # 检查播放列表是否存在，如果不存在则创建
        if playlist_name not in self.playlists:
            self.logger.info(f"播放列表 '{playlist_name}' 不存在，自动创建")
            self.playlists[playlist_name] = []
        
        try:
            # 检查视频是否已在播放列表中（通过bvid判断）
            bvid = video_info.get('bvid', '')
            
            if not bvid:
                self.logger.error("视频信息缺少bvid")
                return False
            
            # 检查是否重复
            for video in self.playlists[playlist_name]:
                if video.get('bvid') == bvid:
                    self.logger.warning(f"视频已在播放列表中: {bvid}")
                    return False
            
            # 添加视频到播放列表
            # 添加时间戳
            video_info['added_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            self.playlists[playlist_name].append(video_info)
            
            # 保存更改
            self.save_playlists()
            
            self.logger.info(f"成功添加视频到播放列表 '{playlist_name}': {video_info.get('title', '')}")
            return True
            
        except Exception as e:
            self.logger.error(f"添加视频到播放列表失败: {str(e)}")
            return False
    
    def remove_from_playlist(self, playlist_name, bvid):
        """
        从播放列表中移除视频
        
        参数:
            playlist_name (str): 播放列表名称
            bvid (str): 视频BV号
            
        返回:
            bool: 移除是否成功
        """
        # 检查播放列表是否存在
        if playlist_name not in self.playlists:
            self.logger.warning(f"播放列表 '{playlist_name}' 不存在")
            return False
        
        try:
            # 查找并移除视频
            initial_length = len(self.playlists[playlist_name])
            
            # 使用列表推导式保留不匹配的视频
            self.playlists[playlist_name] = [
                video for video in self.playlists[playlist_name]
                if video.get('bvid') != bvid
            ]
            
            # 检查是否成功移除
            if len(self.playlists[playlist_name]) == initial_length:
                self.logger.warning(f"视频不在播放列表中: {bvid}")
                return False
            
            # 保存更改
            self.save_playlists()
            
            self.logger.info(f"成功从播放列表 '{playlist_name}' 移除视频: {bvid}")
            return True
            
        except Exception as e:
            self.logger.error(f"从播放列表移除视频失败: {str(e)}")
            return False
    
    def clear_playlist(self, playlist_name):
        """
        清空播放列表
        
        参数:
            playlist_name (str): 播放列表名称
            
        返回:
            bool: 清空是否成功
        """
        # 检查播放列表是否存在
        if playlist_name not in self.playlists:
            self.logger.warning(f"播放列表 '{playlist_name}' 不存在")
            return False
        
        try:
            # 清空播放列表
            self.playlists[playlist_name] = []
            
            # 保存更改
            self.save_playlists()
            
            self.logger.info(f"成功清空播放列表: {playlist_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"清空播放列表失败: {str(e)}")
            return False
    
    def get_playlist_count(self, playlist_name):
        """
        获取播放列表中视频的数量
        
        参数:
            playlist_name (str): 播放列表名称
            
        返回:
            int: 视频数量
        """
        return len(self.playlists.get(playlist_name, []))
    
    def is_video_in_playlist(self, playlist_name, bvid):
        """
        检查视频是否在播放列表中
        
        参数:
            playlist_name (str): 播放列表名称
            bvid (str): 视频BV号
            
        返回:
            bool: 是否在播放列表中
        """
        if playlist_name not in self.playlists:
            return False
        
        for video in self.playlists[playlist_name]:
            if video.get('bvid') == bvid:
                return True
        
        return False
    
    def move_video(self, from_playlist, to_playlist, bvid):
        """
        将视频从一个播放列表移动到另一个播放列表
        
        参数:
            from_playlist (str): 源播放列表名称
            to_playlist (str): 目标播放列表名称
            bvid (str): 视频BV号
            
        返回:
            bool: 移动是否成功
        """
        # 检查源播放列表是否存在
        if from_playlist not in self.playlists:
            self.logger.warning(f"源播放列表 '{from_playlist}' 不存在")
            return False
        
        # 查找视频
        video_info = None
        for video in self.playlists[from_playlist]:
            if video.get('bvid') == bvid:
                video_info = video
                break
        
        if not video_info:
            self.logger.warning(f"视频不在源播放列表中: {bvid}")
            return False
        
        try:
            # 从源播放列表移除
            self.playlists[from_playlist].remove(video_info)
            
            # 添加到目标播放列表（自动创建如果不存在）
            self.add_to_playlist(to_playlist, video_info)
            
            self.logger.info(f"成功移动视频从 '{from_playlist}' 到 '{to_playlist}': {bvid}")
            return True
            
        except Exception as e:
            self.logger.error(f"移动视频失败: {str(e)}")
            return False
    
    def export_playlist(self, playlist_name, export_file):
        """
        导出播放列表到文件
        
        参数:
            playlist_name (str): 播放列表名称
            export_file (str): 导出文件路径
            
        返回:
            bool: 导出是否成功
        """
        if playlist_name not in self.playlists:
            self.logger.warning(f"播放列表 '{playlist_name}' 不存在")
            return False
        
        try:
            # 导出为JSON格式
            with open(export_file, 'w', encoding='utf-8') as file:
                json.dump({
                    'playlist_name': playlist_name,
                    'videos': self.playlists[playlist_name],
                    'export_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }, file, ensure_ascii=False, indent=2)
            
            self.logger.info(f"成功导出播放列表 '{playlist_name}' 到 {export_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"导出播放列表失败: {str(e)}")
            return False
    
    def import_playlist(self, import_file):
        """
        从文件导入播放列表
        
        参数:
            import_file (str): 导入文件路径
            
        返回:
            bool: 导入是否成功
        """
        try:
            # 读取导入文件
            with open(import_file, 'r', encoding='utf-8') as file:
                data = json.load(file)
            
            playlist_name = data.get('playlist_name', '导入的播放列表')
            videos = data.get('videos', [])
            
            # 创建或更新播放列表
            self.playlists[playlist_name] = videos
            
            # 保存更改
            self.save_playlists()
            
            self.logger.info(f"成功导入播放列表 '{playlist_name}'，包含 {len(videos)} 个视频")
            return True
            
        except Exception as e:
            self.logger.error(f"导入播放列表失败: {str(e)}")
            return False