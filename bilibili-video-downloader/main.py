# -*- coding: utf-8 -*-
"""
B站视频下载器 - 主程序入口
这是一个用于个人学习和观看的B站视频下载工具
"""

import sys
import os
from PyQt5.QtWidgets import QApplication
from gui.main_window import MainWindow
from utils.log_utils import LogUtils
import config


def main():
    """
    主函数
    初始化应用程序并启动主窗口
    """
    # 初始化日志系统
    LogUtils.setup_logger(config.LOG_FILE, config.LOG_LEVEL)
    logger = LogUtils.get_logger()
    
    # 打印启动信息
    logger.info("=" * 50)
    logger.info(f"启动 {config.APP_NAME}")
    logger.info(f"版本: {config.APP_VERSION}")
    logger.info("=" * 50)
    
    try:
        # 创建QApplication实例
        # QAAplication是PyQt应用程序的核心类
        app = QApplication(sys.argv)
        
        # 设置应用程序样式
        app.setStyle('Fusion')
        
        # 创建并显示主窗口
        main_window = MainWindow()
        main_window.show()
        
        logger.info("主窗口已显示")
        
        # 进入事件循环
        # app.exec_()会启动Qt事件循环，处理所有事件
        # 直到应用程序退出
        exit_code = app.exec_()
        
        logger.info(f"程序退出，退出码: {exit_code}")
        
        # 返回退出码
        sys.exit(exit_code)
        
    except Exception as e:
        logger.error(f"程序启动失败: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        
        # 由于尚未创建GUI，使用控制台输出错误
        print(f"程序启动失败: {str(e)}")
        traceback.print_exc()
        
        # 等待用户按键后退出（仅在控制台模式）
        input("\n按回车键退出...")
        sys.exit(1)


if __name__ == "__main__":
    """
    当直接运行此文件时，执行main函数
    这确保了只有在直接运行时才会启动应用程序
    """
    # 设置工作目录为程序所在目录
    # 这样无论从哪里运行程序，都能正确找到配置文件和数据文件
    if getattr(sys, 'frozen', False):
        # 如果是打包后的exe文件
        application_path = os.path.dirname(sys.executable)
    else:
        # 如果是Python脚本
        application_path = os.path.dirname(os.path.abspath(__file__))
    
    # 切换到程序目录
    os.chdir(application_path)
    
    # 运行主函数
    main()