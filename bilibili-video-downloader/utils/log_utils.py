# -*- coding: utf-8 -*-
"""
日志工具类
提供日志记录功能，用于记录应用运行时的信息和错误
"""

import logging
import os
from datetime import datetime


class LogUtils:
    """日志工具类"""
    
    _logger = None
    
    @classmethod
    def setup_logger(cls, log_file="app.log", log_level="INFO"):
        """
        配置日志系统
        
        参数:
            log_file (str): 日志文件路径
            log_level (str): 日志级别（DEBUG, INFO, WARNING, ERROR, CRITICAL）
        """
        # 如果已经配置过，直接返回
        if cls._logger is not None:
            return cls._logger
        
        # 创建logger
        cls._logger = logging.getLogger("BilibiliDownloader")
        cls._logger.setLevel(getattr(logging, log_level.upper()))
        
        # 防止重复添加handler
        if not cls._logger.handlers:
            # 创建文件handler
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(getattr(logging, log_level.upper()))
            
            # 创建控制台handler
            console_handler = logging.StreamHandler()
            console_handler.setLevel(getattr(logging, log_level.upper()))
            
            # 创建formatter
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            
            # 设置formatter
            file_handler.setFormatter(formatter)
            console_handler.setFormatter(formatter)
            
            # 添加handler
            cls._logger.addHandler(file_handler)
            cls._logger.addHandler(console_handler)
        
        return cls._logger
    
    @classmethod
    def get_logger(cls):
        """
        获取logger实例
        
        返回:
            logging.Logger: logger实例
        """
        if cls._logger is None:
            cls.setup_logger()
        return cls._logger
    
    @classmethod
    def log_info(cls, message):
        """
        记录信息级别日志
        
        参数:
            message (str): 日志消息
        """
        logger = cls.get_logger()
        logger.info(message)
    
    @classmethod
    def log_debug(cls, message):
        """
        记录调试级别日志
        
        参数:
            message (str): 日志消息
        """
        logger = cls.get_logger()
        logger.debug(message)
    
    @classmethod
    def log_warning(cls, message):
        """
        记录警告级别日志
        
        参数:
            message (str): 日志消息
        """
        logger = cls.get_logger()
        logger.warning(message)
    
    @classmethod
    def log_error(cls, message):
        """
        记录错误级别日志
        
        参数:
            message (str): 日志消息
        """
        logger = cls.get_logger()
        logger.error(message)
    
    @classmethod
    def log_exception(cls, message):
        """
        记录异常日志（包含堆栈跟踪）
        
        参数:
            message (str): 日志消息
        """
        logger = cls.get_logger()
        logger.exception(message)
    
    @classmethod
    def log_critical(cls, message):
        """
        记录严重错误级别日志
        
        参数:
            message (str): 日志消息
        """
        logger = cls.get_logger()
        logger.critical(message)