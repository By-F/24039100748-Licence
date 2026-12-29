# -*- coding: utf-8 -*-
"""
主窗口模块
包含应用程序的主窗口，集成所有功能界面
"""

import sys
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QTabWidget, QLabel, QPushButton, QStatusBar, QAction, QMenuBar, QMessageBox
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QIcon
from gui.search_widget import SearchWidget
from gui.download_widget import DownloadWidget
from gui.playlist_widget import PlaylistWidget
from utils.log_utils import LogUtils
import config


class MainWindow(QMainWindow):
    """主窗口类"""
    
    def __init__(self):
        """
        初始化主窗口
        """
        super().__init__()
        
        # 初始化日志
        self.logger = LogUtils.get_logger()
        
        # 初始化UI
        self.init_ui()
        
        # 创建各个功能界面
        self.create_widgets()
        
        self.logger.info("主窗口初始化完成")
    
    def init_ui(self):
        """
        初始化用户界面
        设置窗口属性、菜单栏、状态栏等
        """
        # 设置窗口标题
        self.setWindowTitle(config.WINDOW_TITLE)
        
        # 设置窗口大小
        self.resize(*config.WINDOW_SIZE)
        
        # 设置窗口图标（可选）
        # self.setWindowIcon(QIcon('icon.png'))
        
        # 创建菜单栏
        self.create_menu()
        
        # 创建状态栏
        self.create_status_bar()
        
        # 设置窗口居中显示
        self.center_window()
    
    def create_menu(self):
        """
        创建菜单栏
        """
        # 创建菜单栏
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu('文件(&F)')
        
        # 导出播放列表
        export_action = QAction('导出播放列表(&E)', self)
        export_action.setShortcut('Ctrl+E')
        export_action.setStatusTip('导出当前播放列表')
        file_menu.addAction(export_action)
        
        # 导入播放列表
        import_action = QAction('导入播放列表(&I)', self)
        import_action.setShortcut('Ctrl+I')
        import_action.setStatusTip('导入播放列表')
        file_menu.addAction(import_action)
        
        file_menu.addSeparator()
        
        # 退出
        exit_action = QAction('退出(&Q)', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.setStatusTip('退出应用程序')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 帮助菜单
        help_menu = menubar.addMenu('帮助(&H)')
        
        # 使用说明
        help_action = QAction('使用说明(&U)', self)
        help_action.setShortcut('F1')
        help_action.setStatusTip('查看使用说明')
        help_action.triggered.connect(self.show_help)
        help_menu.addAction(help_action)
        
        # 关于
        about_action = QAction('关于(&A)', self)
        about_action.setStatusTip('关于本程序')
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def create_status_bar(self):
        """
        创建状态栏
        显示程序状态和操作提示
        """
        self.status_label = QLabel('就绪')
        self.statusBar().addWidget(self.status_label)
    
    def create_widgets(self):
        """
        创建各个功能界面组件
        创建标签页并添加各个功能模块
        """
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # 创建标签页控件
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabPosition(QTabWidget.North)  # 标签页在上方
        
        # 创建各个功能界面
        self.search_widget = SearchWidget(self)
        self.download_widget = DownloadWidget(self)
        self.playlist_widget = PlaylistWidget(self)
        
        # 添加标签页
        self.tab_widget.addTab(self.search_widget, '🔍 搜索')
        self.tab_widget.addTab(self.download_widget, '⬇️ 下载')
        self.tab_widget.addTab(self.playlist_widget, '📋 播放列表')
        
        # 将标签页添加到主布局
        main_layout.addWidget(self.tab_widget)
        
        # 连接标签页切换信号
        self.tab_widget.currentChanged.connect(self.on_tab_changed)
    
    def center_window(self):
        """
        将窗口居中显示
        计算屏幕中心和窗口大小的位置
        """
        # 获取窗口几何信息
        qr = self.frameGeometry()
        
        # 获取屏幕中心点
        center_point = self.screen().availableGeometry().center()
        
        # 移动窗口中心到屏幕中心
        qr.moveCenter(center_point)
        
        # 移动窗口到计算出的位置
        self.move(qr.topLeft())
    
    def on_tab_changed(self, index):
        """
        标签页切换事件处理
        
        参数:
            index (int): 切换到的标签页索引
        """
        # 获取切换到的标签页名称
        tab_text = self.tab_widget.tabText(index)
        
        # 更新状态栏
        self.status_label.setText(f'当前页面: {tab_text}')
        
        # 如果切换到下载页面，刷新下载列表
        if index == 1:  # 下载页面
            pass
        # 如果切换到播放列表页面，刷新播放列表
        elif index == 2:  # 播放列表页面
            self.playlist_widget.refresh_playlist_names()
    
    def show_help(self):
        """
        显示帮助信息
        """
        help_text = """
        <h2>B站视频下载器 - 使用说明</h2>
        
        <h3>1. 搜索功能</h3>
        <p>在搜索页面输入关键词，点击搜索按钮即可搜索视频。</p>
        <p>搜索结果会显示视频的标题、作者、时长、发布时间等信息。</p>
        <p>点击视频可以查看详细信息，并可以添加到下载队列或播放列表。</p>
        
        <h3>2. 下载功能</h3>
        <p>在下载页面可以查看所有的下载任务。</p>
        <p>支持暂停、继续、取消下载操作。</p>
        <p>下载完成的视频会自动保存到downloads目录。</p>
        
        <h3>3. 播放列表管理</h3>
        <p>在播放列表页面可以创建、编辑、删除播放列表。</p>
        <p>可以将搜索到的视频添加到播放列表中进行管理。</p>
        <p>支持导出和导入播放列表。</p>
        
        <h3>4. 快捷键</h3>
        <ul>
            <li><b>Ctrl+Q</b> - 退出程序</li>
            <li><b>F1</b> - 显示帮助</li>
        </ul>
        
        <h3>5. 注意事项</h3>
        <p>⚠️ 本应用仅用于个人学习和观看，不得用于商业用途或公开发布。</p>
        <p>⚠️ 请尊重原创作者的版权，下载的视频不得进行二次传播。</p>
        <p>⚠️ 遵守B站的使用规范，避免频繁请求。</p>
        """
        
        QMessageBox.information(self, '使用说明', help_text)
    
    def show_about(self):
        """
        显示关于对话框
        """
        about_text = f"""
        <h2>{config.APP_NAME}</h2>
        <p>版本: {config.APP_VERSION}</p>
        <p>一个简单易用的B站视频下载工具，用于个人学习和观看。</p>
        <p>基于Python + PyQt5开发。</p>
        <hr>
        <p>⚠️ 免责声明：</p>
        <p>本软件仅供学习交流使用，用户应遵守相关法律法规和B站的服务条款。</p>
        <p>使用者对自己使用本软件的行为负全部责任，开发者不承担任何责任。</p>
        """
        
        QMessageBox.about(self, '关于', about_text)
    
    def update_status(self, message):
        """
        更新状态栏信息
        
        参数:
            message (str): 状态消息
        """
        self.status_label.setText(message)
    
    def closeEvent(self, event):
        """
        窗口关闭事件处理
        在关闭窗口前进行一些清理工作
        
        参数:
            event (QCloseEvent): 关闭事件对象
        """
        # 询问用户是否确认退出
        reply = QMessageBox.question(
            self,
            '确认退出',
            '确定要退出吗？',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.logger.info("程序退出")
            event.accept()
        else:
            event.ignore()