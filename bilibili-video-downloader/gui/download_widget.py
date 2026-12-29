# -*- coding: utf-8 -*-
"""
下载界面模块
提供视频下载任务管理和进度显示功能
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QProgressBar, QListWidget, QListWidgetItem, QMessageBox, QTabWidget
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont
from core.video_downloader import VideoDownloader
from core.bilibili_api import BilibiliAPI
from utils.log_utils import LogUtils
from utils.file_utils import FileUtils
import config


class DownloadThread(QThread):
    """下载线程类，用于在后台执行下载操作"""
    
    # 定义信号：进度更新信号
    progress_update = pyqtSignal(int, int, float)  # 当前大小, 总大小, 速度
    # 定义信号：下载完成信号
    download_finished = pyqtSignal(bool, str)  # 是否成功, 消息
    
    def __init__(self, url, save_path, filename=None):
        """
        初始化下载线程
        
        参数:
            url (str): 下载URL
            save_path (str): 保存路径
            filename (str): 文件名
        """
        super().__init__()
        self.url = url
        self.save_path = save_path
        self.filename = filename
        self.logger = LogUtils.get_logger()
    
    def run(self):
        """
        线程运行方法，执行下载操作
        """
        try:
            # 创建下载器
            downloader = VideoDownloader()
            
            # 定义进度回调函数
            def progress_callback(downloaded, total, speed):
                self.progress_update.emit(downloaded, total, speed)
            
            # 开始下载
            success = downloader.download_video(
                self.url, 
                self.save_path, 
                self.filename, 
                progress_callback
            )
            
            # 发送完成信号
            if success:
                self.download_finished.emit(True, "下载完成")
            else:
                self.download_finished.emit(False, "下载失败")
                
        except Exception as e:
            self.logger.error(f"下载线程异常: {str(e)}")
            self.download_finished.emit(False, f"下载出错: {str(e)}")


class DownloadWidget(QWidget):
    """下载界面类"""
    
    def __init__(self, main_window):
        """
        初始化下载界面
        
        参数:
            main_window (MainWindow): 主窗口对象
        """
        super().__init__()
        self.main_window = main_window
        
        # 初始化日志
        self.logger = LogUtils.get_logger()
        
        # 初始化下载器
        self.downloader = VideoDownloader()
        
        # 下载任务列表
        self.download_tasks = []
        
        # 初始化UI
        self.init_ui()
        
        # 创建定时器，用于定期更新下载进度
        self.progress_timer = QTimer()
        self.progress_timer.timeout.connect(self.update_all_progress)
        self.progress_timer.start(1000)  # 每秒更新一次
    
    def init_ui(self):
        """
        初始化用户界面
        """
        # 创建主布局
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # 创建标签页
        tab_widget = QTabWidget()
        
        # 下载队列页面
        queue_tab = QWidget()
        queue_layout = QVBoxLayout()
        queue_tab.setLayout(queue_layout)
        
        # 提示标签
        hint_label = QLabel("💡 提示: 从搜索页面添加视频到下载队列")
        hint_label.setStyleSheet("color: #666; font-size: 9pt;")
        queue_layout.addWidget(hint_label)
        
        # 创建下载任务列表
        self.download_list = QListWidget()
        self.download_list.setFont(QFont("Arial", 9))
        queue_layout.addWidget(self.download_list)
        
        # 操作按钮区域
        button_layout = QHBoxLayout()
        
        # 暂停按钮
        self.pause_button = QPushButton("⏸️ 暂停")
        self.pause_button.setFont(QFont("Arial", 10))
        self.pause_button.setEnabled(False)
        self.pause_button.clicked.connect(self.on_pause_download)
        button_layout.addWidget(self.pause_button)
        
        # 继续按钮
        self.resume_button = QPushButton("▶️ 继续")
        self.resume_button.setFont(QFont("Arial", 10))
        self.resume_button.setEnabled(False)
        self.resume_button.clicked.connect(self.on_resume_download)
        button_layout.addWidget(self.resume_button)
        
        # 取消按钮
        self.cancel_button = QPushButton("❌ 取消")
        self.cancel_button.setFont(QFont("Arial", 10))
        self.cancel_button.setEnabled(False)
        self.cancel_button.clicked.connect(self.on_cancel_download)
        button_layout.addWidget(self.cancel_button)
        
        # 清空完成按钮
        self.clear_finished_button = QPushButton("🗑️ 清空已完成")
        self.clear_finished_button.setFont(QFont("Arial", 10))
        self.clear_finished_button.clicked.connect(self.on_clear_finished)
        button_layout.addWidget(self.clear_finished_button)
        
        queue_layout.addLayout(button_layout)
        
        # 下载历史页面
        history_tab = QWidget()
        history_layout = QVBoxLayout()
        history_tab.setLayout(history_layout)
        
        # 提示标签
        history_hint_label = QLabel("📁 下载历史记录")
        history_hint_label.setFont(QFont("Arial", 12, QFont.Bold))
        history_layout.addWidget(history_hint_label)
        
        # 创建下载历史列表
        self.history_list = QListWidget()
        self.history_list.setFont(QFont("Arial", 9))
        history_layout.addWidget(self.history_list)
        
        # 添加标签页
        tab_widget.addTab(queue_tab, "📥 下载队列")
        tab_widget.addTab(history_tab, "📜 下载历史")
        
        layout.addWidget(tab_widget)
        
        # 状态信息区域
        status_layout = QHBoxLayout()
        
        self.status_label = QLabel("就绪")
        self.status_label.setFont(QFont("Arial", 9))
        status_layout.addWidget(self.status_label)
        
        layout.addLayout(status_layout)
    
    def add_download_task(self, video_info):
        """
        添加下载任务
        
        参数:
            video_info (dict): 视频信息
        """
        # 创建任务字典
        task = {
            'video_info': video_info,
            'status': '等待中',  # 等待中, 下载中, 暂停中, 已完成, 已失败
            'downloaded': 0,     # 已下载大小（字节）
            'total': 0,          # 总大小（字节）
            'speed': 0,          # 下载速度（字节/秒）
            'url': '',           # 下载URL
            'save_path': config.DOWNLOAD_DIR,
            'filename': '',      # 文件名
            'thread': None       # 下载线程
        }
        
        # 生成文件名
        title = video_info.get('title', '未知标题')
        task['filename'] = FileUtils.sanitize_filename(title) + '.mp4'
        
        # 获取视频下载URL
        # 将BV号转换为视频页面URL
        # yt-dlp会自动解析获取真实的视频下载地址
        bvid = video_info.get('bvid', '')
        task['url'] = f"{config.BILIBILI_WEB_BASE}/video/{bvid}"
        
        # 添加到任务列表
        self.download_tasks.append(task)
        
        # 添加到UI列表
        self.add_task_to_list(task)
        
        # 自动开始下载
        self.start_download(task)
        
        self.logger.info(f"添加下载任务: {title}")
    
    def add_task_to_list(self, task):
        """
        添加任务到UI列表
        
        参数:
            task (dict): 任务字典
        """
        # 创建列表项
        item = QListWidgetItem()
        
        # 设置文本
        video_info = task['video_info']
        title = video_info.get('title', '未知标题')
        author = video_info.get('author', '未知作者')
        
        text = f"⬇️ {title}\n👤 {author}\n状态: {task['status']}"
        item.setText(text)
        
        # 保存任务信息
        item.setData(Qt.UserRole, task)
        
        # 添加到列表
        self.download_list.addItem(item)
    
    def start_download(self, task):
        """
        开始下载任务
        
        参数:
            task (dict): 任务字典
        """
        try:
            # 更新任务状态
            task['status'] = '下载中'
            
            # 创建并启动下载线程
            # 注意：由于B站视频下载需要复杂的处理，这里使用模拟下载
            # 实际使用时需要调用video_downloader.py中的方法
            
            # 创建下载线程
            download_thread = DownloadThread(
                task['url'],
                task['save_path'],
                task['filename']
            )
            
            # 连接信号
            download_thread.progress_update.connect(
                lambda d, t, s: self.on_download_progress(task, d, t, s)
            )
            download_thread.download_finished.connect(
                lambda success, msg: self.on_download_finished(task, success, msg)
            )
            
            # 保存线程引用
            task['thread'] = download_thread
            
            # 启动线程
            download_thread.start()
            
            # 更新UI
            self.update_task_display(task)
            
        except Exception as e:
            self.logger.error(f"启动下载失败: {str(e)}")
            task['status'] = '已失败'
            self.update_task_display(task)
    
    def on_download_progress(self, task, downloaded, total, speed):
        """
        下载进度更新事件处理
        
        参数:
            task (dict): 任务字典
            downloaded (int): 已下载大小
            total (int): 总大小
            speed (float): 下载速度
        """
        # 更新任务信息
        task['downloaded'] = downloaded
        task['total'] = total
        task['speed'] = speed
        
        # 更新UI显示
        self.update_task_display(task)
    
    def on_download_finished(self, task, success, message):
        """
        下载完成事件处理
        
        参数:
            task (dict): 任务字典
            success (bool): 是否成功
            message (str): 消息
        """
        # 更新任务状态
        if success:
            task['status'] = '已完成'
            # 添加到下载历史
            self.add_to_history(task)
            QMessageBox.information(self, "下载完成", f"{task['video_info'].get('title', '')} 下载完成！")
        else:
            task['status'] = '已失败'
            QMessageBox.warning(self, "下载失败", f"{task['video_info'].get('title', '')} {message}")
        
        # 更新UI
        self.update_task_display(task)
        
        # 启用/禁用按钮
        self.update_button_state()
    
    def update_task_display(self, task):
        """
        更新任务在列表中的显示
        
        参数:
            task (dict): 任务字典
        """
        # 查找对应的列表项
        for i in range(self.download_list.count()):
            item = self.download_list.item(i)
            current_task = item.data(Qt.UserRole)
            
            if current_task == task:
                # 更新显示文本
                video_info = task['video_info']
                title = video_info.get('title', '未知标题')
                author = video_info.get('author', '未知作者')
                
                # 格式化进度
                if task['total'] > 0:
                    progress = (task['downloaded'] / task['total']) * 100
                    downloaded_str = FileUtils.format_size(task['downloaded'])
                    total_str = FileUtils.format_size(task['total'])
                    speed_str = FileUtils.format_size(task['speed']) + '/s'
                    
                    text = f"⬇️ {title}\n👤 {author}\n状态: {task['status']} | 进度: {progress:.1f}% ({downloaded_str}/{total_str}) | 速度: {speed_str}"
                else:
                    text = f"⬇️ {title}\n👤 {author}\n状态: {task['status']}"
                
                item.setText(text)
                break
    
    def update_all_progress(self):
        """
        定期更新所有下载任务的进度
        这个方法通过定时器定期调用
        """
        pass  # 实际的进度更新通过信号处理
    
    def add_to_history(self, task):
        """
        添加任务到下载历史
        
        参数:
            task (dict): 任务字典
        """
        # 创建列表项
        item = QListWidgetItem()
        
        # 设置文本
        video_info = task['video_info']
        title = video_info.get('title', '未知标题')
        author = video_info.get('author', '未知作者')
        
        text = f"✅ {title}\n👤 {author}\n时间: {self.get_current_time()}"
        item.setText(text)
        
        # 添加到历史列表
        self.history_list.addItem(item)
        
        # 更新状态栏
        self.main_window.update_status(f"下载完成: {title}")
    
    def get_current_time(self):
        """
        获取当前时间字符串
        
        返回:
            str: 当前时间字符串
        """
        from datetime import datetime
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    def on_pause_download(self):
        """
        暂停下载按钮点击事件处理
        """
        # 获取当前选中的任务
        current_item = self.download_list.currentItem()
        
        if not current_item:
            QMessageBox.warning(self, "提示", "请先选择一个下载任务！")
            return
        
        task = current_item.data(Qt.UserRole)
        
        if task['status'] != '下载中':
            QMessageBox.warning(self, "提示", "只能暂停正在下载的任务！")
            return
        
        try:
            # 暂停下载
            if task['thread']:
                # 暂停线程（需要在DownloadThread中实现暂停功能）
                pass
            
            task['status'] = '暂停中'
            self.update_task_display(task)
            
            self.logger.info(f"暂停下载: {task['video_info'].get('title', '')}")
            
        except Exception as e:
            self.logger.error(f"暂停下载失败: {str(e)}")
    
    def on_resume_download(self):
        """
        继续下载按钮点击事件处理
        """
        # 获取当前选中的任务
        current_item = self.download_list.currentItem()
        
        if not current_item:
            QMessageBox.warning(self, "提示", "请先选择一个下载任务！")
            return
        
        task = current_item.data(Qt.UserRole)
        
        if task['status'] != '暂停中':
            QMessageBox.warning(self, "提示", "只能继续暂停中的任务！")
            return
        
        try:
            # 继续下载
            self.start_download(task)
            
            self.logger.info(f"继续下载: {task['video_info'].get('title', '')}")
            
        except Exception as e:
            self.logger.error(f"继续下载失败: {str(e)}")
    
    def on_cancel_download(self):
        """
        取消下载按钮点击事件处理
        """
        # 获取当前选中的任务
        current_item = self.download_list.currentItem()
        
        if not current_item:
            QMessageBox.warning(self, "提示", "请先选择一个下载任务！")
            return
        
        task = current_item.data(Qt.UserRole)
        
        # 确认对话框
        reply = QMessageBox.question(
            self,
            '确认取消',
            f'确定要取消下载 "{task["video_info"].get("title", "")}" 吗？',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        try:
            # 取消下载
            if task['thread'] and task['thread'].isRunning():
                task['thread'].terminate()
                task['thread'].wait()
            
            # 从任务列表中移除
            self.download_tasks.remove(task)
            
            # 从UI列表中移除
            row = self.download_list.row(current_item)
            self.download_list.takeItem(row)
            
            self.logger.info(f"取消下载: {task['video_info'].get('title', '')}")
            
        except Exception as e:
            self.logger.error(f"取消下载失败: {str(e)}")
        
        # 更新按钮状态
        self.update_button_state()
    
    def on_clear_finished(self):
        """
        清空已完成下载按钮点击事件处理
        """
        # 确认对话框
        reply = QMessageBox.question(
            self,
            '确认清空',
            '确定要清空所有已完成的下载任务吗？',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        try:
            # 获取所有已完成的任务
            finished_tasks = [task for task in self.download_tasks if task['status'] == '已完成']
            
            # 从任务列表中移除
            for task in finished_tasks:
                self.download_tasks.remove(task)
            
            # 清空UI列表并重新添加未完成的任务
            self.download_list.clear()
            for task in self.download_tasks:
                self.add_task_to_list(task)
            
            self.logger.info(f"清空 {len(finished_tasks)} 个已完成的下载任务")
            
            # 更新按钮状态
            self.update_button_state()
            
        except Exception as e:
            self.logger.error(f"清空已完成任务失败: {str(e)}")
    
    def on_selection_changed(self):
        """
        列表选择改变事件处理
        更新按钮状态
        """
        self.update_button_state()
    
    def update_button_state(self):
        """
        更新按钮的启用/禁用状态
        """
        # 获取当前选中的任务
        current_item = self.download_list.currentItem()
        
        if not current_item:
            # 没有选中任务，禁用所有操作按钮
            self.pause_button.setEnabled(False)
            self.resume_button.setEnabled(False)
            self.cancel_button.setEnabled(False)
            return
        
        task = current_item.data(Qt.UserRole)
        status = task['status']
        
        # 根据任务状态启用/禁用按钮
        self.pause_button.setEnabled(status == '下载中')
        self.resume_button.setEnabled(status == '暂停中')
        self.cancel_button.setEnabled(status in ['下载中', '暂停中', '等待中'])