# -*- coding: utf-8 -*-
"""
文件操作工具类
提供文件和目录操作的常用方法
"""

import os
import re
from pathlib import Path


class FileUtils:
    """文件操作工具类"""
    
    @staticmethod
    def ensure_dir(path):
        """
        确保目录存在，如果不存在则创建
        
        参数:
            path (str): 目录路径
            
        返回:
            str: 目录路径
        """
        # 如果目录不存在，则创建（包括所有必要的父目录）
        if not os.path.exists(path):
            os.makedirs(path)
        return path
    
    @staticmethod
    def sanitize_filename(filename):
        """
        清理文件名，移除或替换非法字符
        
        参数:
            filename (str): 原始文件名
            
        返回:
            str: 清理后的文件名
        """
        # Windows系统不允许的字符: \ / : * ? " < > |
        # 将这些字符替换为下划线
        illegal_chars = r'[\\/:*?"<>|]'
        cleaned = re.sub(illegal_chars, '_', filename)
        
        # 移除文件名开头和结尾的空格和点
        cleaned = cleaned.strip('. ')
        
        # 如果清理后文件名为空，返回默认名称
        if not cleaned:
            cleaned = "unnamed"
        
        return cleaned
    
    @staticmethod
    def format_size(bytes_size):
        """
        格式化文件大小显示
        
        参数:
            bytes_size (int): 文件大小（字节）
            
        返回:
            str: 格式化后的文件大小字符串
        """
        if bytes_size is None:
            return "0 B"
        
        # 定义单位
        units = ['B', 'KB', 'MB', 'GB', 'TB']
        
        # 计算合适的单位
        size = float(bytes_size)
        unit_index = 0
        
        while size >= 1024 and unit_index < len(units) - 1:
            size /= 1024
            unit_index += 1
        
        # 格式化为两位小数
        return f"{size:.2f} {units[unit_index]}"
    
    @staticmethod
    def get_file_size(file_path):
        """
        获取文件大小
        
        参数:
            file_path (str): 文件路径
            
        返回:
            int: 文件大小（字节），如果文件不存在返回0
        """
        try:
            if os.path.exists(file_path):
                return os.path.getsize(file_path)
            return 0
        except Exception:
            return 0
    
    @staticmethod
    def file_exists(file_path):
        """
        检查文件是否存在
        
        参数:
            file_path (str): 文件路径
            
        返回:
            bool: 文件是否存在
        """
        return os.path.exists(file_path)
    
    @staticmethod
    def get_filename_without_extension(file_path):
        """
        获取不含扩展名的文件名
        
        参数:
            file_path (str): 文件路径
            
        返回:
            str: 不含扩展名的文件名
        """
        return Path(file_path).stem
    
    @staticmethod
    def get_file_extension(file_path):
        """
        获取文件扩展名
        
        参数:
            file_path (str): 文件路径
            
        返回:
            str: 文件扩展名（包含点）
        """
        return Path(file_path).suffix