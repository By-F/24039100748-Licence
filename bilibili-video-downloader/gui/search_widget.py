# -*- coding: utf-8 -*-
"""
搜索界面模块
提供视频搜索功能，显示搜索结果
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, 
    QLabel, QListWidget, QListWidgetItem, QMessageBox, QProgressBar,
    QComboBox, QSplitter, QTextEdit, QFrame
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QPixmap, QFont
import config
from core.bilibili_api import BilibiliAPI
from core.playlist_manager import PlaylistManager
from utils.log_utils import LogUtils


class SearchThread(QThread):
    """搜索线程类，用于在后台执行搜索操作"""
    
    # 定义信号：搜索完成时发送结果
    search_finished = pyqtSignal(list)
    # 定义信号：搜索出错时发送错误信息
    search_error = pyqtSignal(str)
    
    def __init__(self, keyword, page=1):
        """
        初始化搜索线程
        
        参数:
            keyword (str): 搜索关键词
            page (int): 页码
        """
        super().__init__()
        self.keyword = keyword
        self.page = page
        self.logger = LogUtils.get_logger()
    
    def run(self):
        """
        线程运行方法，执行搜索操作
        """
        try:
            # 创建B站API客户端
            api = BilibiliAPI()
            
            # 执行搜索
            results = api.search_videos(self.keyword, self.page)
            
            # 关闭API客户端
            api.close()
            
            if results is not None:
                # 发送搜索结果信号
                self.search_finished.emit(results)
            else:
                # 发送错误信号
                self.search_error.emit("搜索失败，请稍后重试")
                
        except Exception as e:
            self.logger.error(f"搜索线程异常: {str(e)}")
            self.search_error.emit(f"搜索出错: {str(e)}")


class SearchWidget(QWidget):
    """搜索界面类"""
    
    def __init__(self, main_window):
        """
        初始化搜索界面
        
        参数:
            main_window (MainWindow): 主窗口对象
        """
        super().__init__()
        self.main_window = main_window
        
        # 初始化日志
        self.logger = LogUtils.get_logger()
        
        # 初始化API客户端
        self.api = BilibiliAPI()
        
        # 初始化播放列表管理器
        self.playlist_manager = PlaylistManager()
        
        # 搜索结果
        self.search_results = []
        
        # 当前页码
        self.current_page = 1
        
        # 当前关键词
        self.current_keyword = ""
        
        # 搜索线程
        self.search_thread = None
        
        # 初始化UI
        self.init_ui()
    
    def init_ui(self):
        """
        初始化用户界面
        """
        # 创建主布局
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # 创建搜索区域
        search_layout = self.create_search_area()
        layout.addLayout(search_layout)
        
        # 创建分割器
        splitter = QSplitter(Qt.Horizontal)
        
        # 创建搜索结果列表
        self.result_list = self.create_result_list()
        splitter.addWidget(self.result_list)
        
        # 创建视频详情区域
        self.detail_area = self.create_detail_area()
        splitter.addWidget(self.detail_area)
        
        # 设置分割器比例（列表占60%，详情占40%）
        splitter.setStretchFactor(0, 6)
        splitter.setStretchFactor(1, 4)
        
        layout.addWidget(splitter)
        
        # 创建分页控制区域
        page_layout = self.create_page_control()
        layout.addLayout(page_layout)
    
    def create_search_area(self):
        """
        创建搜索区域
        
        返回:
            QHBoxLayout: 搜索区域的布局
        """
        layout = QHBoxLayout()
        
        # 搜索标签
        label = QLabel("搜索视频:")
        label.setFont(QFont("Arial", 10))
        layout.addWidget(label)
        
        # 搜索输入框
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("请输入视频关键词...")
        self.search_input.setFont(QFont("Arial", 10))
        self.search_input.setMinimumHeight(35)
        layout.addWidget(self.search_input, 3)
        
        # 搜索按钮
        self.search_button = QPushButton("🔍 搜索")
        self.search_button.setFont(QFont("Arial", 10))
        self.search_button.setMinimumHeight(35)
        self.search_button.clicked.connect(self.on_search)
        layout.addWidget(self.search_button)
        
        # 提示标签
        hint_label = QLabel("💡 提示: 点击搜索结果查看详情，可添加到下载或播放列表")
        hint_label.setStyleSheet("color: #666; font-size: 9pt;")
        layout.addWidget(hint_label)
        
        return layout
    
    def create_result_list(self):
        """
        创建搜索结果列表
        
        返回:
            QListWidget: 搜索结果列表控件
        """
        result_list = QListWidget()
        result_list.setFont(QFont("Arial", 9))
        result_list.itemClicked.connect(self.on_result_clicked)
        return result_list
    
    def create_detail_area(self):
        """
        创建视频详情区域
        
        返回:
            QFrame: 详情区域的框架控件
        """
        detail_frame = QFrame()
        detail_frame.setFrameShape(QFrame.StyledPanel)
        
        layout = QVBoxLayout()
        detail_frame.setLayout(layout)
        
        # 视频标题
        self.title_label = QLabel("请选择一个视频查看详情")
        self.title_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.title_label.setWordWrap(True)
        layout.addWidget(self.title_label)
        
        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        layout.addWidget(line)
        
        # 视频信息文本框
        self.detail_text = QTextEdit()
        self.detail_text.setReadOnly(True)
        self.detail_text.setFont(QFont("Arial", 9))
        layout.addWidget(self.detail_text)
        
        # 操作按钮区域
        button_layout = QHBoxLayout()
        
        # 添加到下载按钮
        self.add_download_button = QPushButton("⬇️ 加入下载")
        self.add_download_button.setEnabled(False)
        self.add_download_button.setFont(QFont("Arial", 10))
        self.add_download_button.clicked.connect(self.on_add_to_download)
        button_layout.addWidget(self.add_download_button)
        
        # 添加到播放列表按钮
        self.add_playlist_button = QPushButton("📋 加入播放列表")
        self.add_playlist_button.setEnabled(False)
        self.add_playlist_button.setFont(QFont("Arial", 10))
        self.add_playlist_button.clicked.connect(self.on_add_to_playlist)
        button_layout.addWidget(self.add_playlist_button)
        
        layout.addLayout(button_layout)
        
        return detail_frame
    
    def create_page_control(self):
        """
        创建分页控制区域
        
        返回:
            QHBoxLayout: 分页控制的布局
        """
        layout = QHBoxLayout()
        
        # 页面信息标签
        self.page_label = QLabel("第 1 页")
        self.page_label.setFont(QFont("Arial", 9))
        layout.addWidget(self.page_label)
        
        layout.addStretch()
        
        # 上一页按钮
        self.prev_page_button = QPushButton("⬅️ 上一页")
        self.prev_page_button.setEnabled(False)
        self.prev_page_button.setFont(QFont("Arial", 9))
        self.prev_page_button.clicked.connect(self.on_prev_page)
        layout.addWidget(self.prev_page_button)
        
        # 下一页按钮
        self.next_page_button = QPushButton("下一页 ➡️")
        self.next_page_button.setEnabled(False)
        self.next_page_button.setFont(QFont("Arial", 9))
        self.next_page_button.clicked.connect(self.on_next_page)
        layout.addWidget(self.next_page_button)
        
        return layout
    
    def on_search(self):
        """
        搜索按钮点击事件处理
        """
        # 获取搜索关键词
        keyword = self.search_input.text().strip()
        
        # 检查关键词是否为空
        if not keyword:
            QMessageBox.warning(self, "提示", "请输入搜索关键词！")
            return
        
        # 保存当前关键词和页码
        self.current_keyword = keyword
        self.current_page = 1
        
        # 更新状态栏
        self.main_window.update_status(f"正在搜索: {keyword}")
        
        # 清空搜索结果
        self.result_list.clear()
        self.search_results = []
        
        # 禁用搜索按钮
        self.search_button.setEnabled(False)
        self.search_button.setText("搜索中...")
        
        # 创建并启动搜索线程
        self.search_thread = SearchThread(keyword, self.current_page)
        self.search_thread.search_finished.connect(self.on_search_finished)
        self.search_thread.search_error.connect(self.on_search_error)
        self.search_thread.start()
    
    def on_search_finished(self, results):
        """
        搜索完成事件处理
        
        参数:
            results (list): 搜索结果列表
        """
        # 保存搜索结果
        self.search_results = results
        
        # 清空结果列表
        self.result_list.clear()
        
        # 添加搜索结果到列表
        for video in results:
            # 创建列表项
            item = QListWidgetItem()
            
            # 设置文本（显示视频标题和作者）
            title = video.get('title', '未知标题')
            author = video.get('author', '未知作者')
            duration = video.get('duration_formatted', '未知时长')
            view = video.get('view_formatted', '0')
            
            text = f"📺 {title}\n👤 {author} | ⏱️ {duration} | 👁️ {view}"
            item.setText(text)
            
            # 保存视频信息到列表项
            item.setData(Qt.UserRole, video)
            
            # 添加到列表
            self.result_list.addItem(item)
        
        # 更新分页控制
        self.update_page_control()
        
        # 恢复搜索按钮
        self.search_button.setEnabled(True)
        self.search_button.setText("🔍 搜索")
        
        # 更新状态栏
        self.main_window.update_status(f"搜索完成，找到 {len(results)} 个视频")
        
        self.logger.info(f"搜索完成: {self.current_keyword}, 找到 {len(results)} 个视频")
    
    def on_search_error(self, error_message):
        """
        搜索错误事件处理
        
        参数:
            error_message (str): 错误信息
        """
        QMessageBox.critical(self, "搜索失败", error_message)
        
        # 恢复搜索按钮
        self.search_button.setEnabled(True)
        self.search_button.setText("🔍 搜索")
        
        # 更新状态栏
        self.main_window.update_status("搜索失败")
        
        self.logger.error(f"搜索失败: {error_message}")
    
    def on_result_clicked(self, item):
        """
        搜索结果点击事件处理
        
        参数:
            item (QListWidgetItem): 被点击的列表项
        """
        # 获取视频信息
        video_info = item.data(Qt.UserRole)
        
        if not video_info:
            return
        
        # 显示视频详情
        self.show_video_detail(video_info)
        
        # 启用操作按钮
        self.add_download_button.setEnabled(True)
        self.add_playlist_button.setEnabled(True)
        
        # 保存当前选中的视频信息
        self.current_video = video_info
    
    def show_video_detail(self, video_info):
        """
        显示视频详情
        
        参数:
            video_info (dict): 视频信息字典
        """
        # 设置标题
        self.title_label.setText(video_info.get('title', '未知标题'))
        
        # 构建详情文本
        detail = f"""
        <h3>视频信息</h3>
        <p><b>BV号:</b> {video_info.get('bvid', '未知')}</p>
        <p><b>作者:</b> {video_info.get('author', '未知')}</p>
        <p><b>时长:</b> {video_info.get('duration_formatted', '未知')}</p>
        <p><b>发布时间:</b> {video_info.get('pubdate_formatted', '未知')}</p>
        
        <h3>统计数据</h3>
        <p><b>播放量:</b> {video_info.get('view_formatted', '0')}</p>
        <p><b>弹幕数:</b> {video_info.get('danmaku_formatted', '0')}</p>
        <p><b>评论数:</b> {video_info.get('comment_formatted', '0')}</p>
        <p><b>收藏数:</b> {video_info.get('favorite_formatted', '0')}</p>
        
        <h3>简介</h3>
        <p>{video_info.get('description', '暂无简介') or '暂无简介'}</p>
        """
        
        self.detail_text.setHtml(detail)
    
    def on_add_to_download(self):
        """
        添加到下载按钮点击事件处理
        """
        if not hasattr(self, 'current_video'):
            return
        
        video_info = self.current_video
        
        # 切换到下载页面
        self.main_window.tab_widget.setCurrentIndex(1)
        
        # 将视频信息传递给下载页面
        self.main_window.download_widget.add_download_task(video_info)
        
        self.logger.info(f"添加视频到下载队列: {video_info.get('title', '')}")
    
    def on_add_to_playlist(self):
        """
        添加到播放列表按钮点击事件处理
        """
        if not hasattr(self, 'current_video'):
            return
        
        video_info = self.current_video
        
        # 获取所有播放列表
        playlists = self.playlist_manager.get_all_playlists()
        
        if not playlists:
            # 如果没有播放列表，提示创建
            reply = QMessageBox.question(
                self,
                "创建播放列表",
                "当前没有播放列表，是否创建一个默认播放列表？",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                # 创建默认播放列表
                self.playlist_manager.create_playlist("我的收藏")
                playlists = ["我的收藏"]
            else:
                return
        
        # 显示选择对话框
        from PyQt5.QtWidgets import QInputDialog
        
        playlist_name, ok = QInputDialog.getItem(
            self,
            "选择播放列表",
            "请选择要添加到的播放列表:",
            playlists,
            0,
            False
        )
        
        if ok and playlist_name:
            # 添加到播放列表
            success = self.playlist_manager.add_to_playlist(playlist_name, video_info)
            
            if success:
                QMessageBox.information(
                    self,
                    "成功",
                    f"已成功添加到播放列表: {playlist_name}"
                )
                self.logger.info(f"添加视频到播放列表 {playlist_name}")
            else:
                QMessageBox.warning(
                    self,
                    "失败",
                    "添加到播放列表失败"
                )
    
    def on_prev_page(self):
        """
        上一页按钮点击事件处理
        """
        if self.current_page > 1:
            self.current_page -= 1
            self.search_page()
    
    def on_next_page(self):
        """
        下一页按钮点击事件处理
        """
        self.current_page += 1
        self.search_page()
    
    def search_page(self):
        """
        搜索指定页码的内容
        """
        # 更新状态栏
        self.main_window.update_status(f"正在搜索第 {self.current_page} 页...")
        
        # 清空搜索结果
        self.result_list.clear()
        
        # 禁用搜索按钮
        self.search_button.setEnabled(False)
        self.search_button.setText("搜索中...")
        
        # 创建并启动搜索线程
        self.search_thread = SearchThread(self.current_keyword, self.current_page)
        self.search_thread.search_finished.connect(self.on_search_finished)
        self.search_thread.search_error.connect(self.on_search_error)
        self.search_thread.start()
    
    def update_page_control(self):
        """
        更新分页控制状态
        """
        # 更新页码标签
        self.page_label.setText(f"第 {self.current_page} 页")
        
        # 更新按钮状态
        self.prev_page_button.setEnabled(self.current_page > 1)
        self.next_page_button.setEnabled(len(self.search_results) >= config.SEARCH_PAGE_SIZE)