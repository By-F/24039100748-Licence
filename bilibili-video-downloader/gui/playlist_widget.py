# -*- coding: utf-8 -*-
"""
播放列表界面模块
提供播放列表管理功能，包括创建、编辑、删除等
"""

import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QListWidget, QListWidgetItem, QMessageBox, QLineEdit, 
    QInputDialog, QMenu, QAction, QFileDialog, QSplitter
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from core.playlist_manager import PlaylistManager
from utils.log_utils import LogUtils


class PlaylistWidget(QWidget):
    """播放列表界面类"""
    
    def __init__(self, main_window):
        """
        初始化播放列表界面
        
        参数:
            main_window (MainWindow): 主窗口对象
        """
        super().__init__()
        self.main_window = main_window
        
        # 初始化日志
        self.logger = LogUtils.get_logger()
        
        # 初始化播放列表管理器
        self.playlist_manager = PlaylistManager()
        
        # 当前选中的播放列表
        self.current_playlist = None
        
        # 初始化UI
        self.init_ui()
        
        # 刷新播放列表名称
        self.refresh_playlist_names()
    
    def init_ui(self):
        """
        初始化用户界面
        """
        # 创建主布局
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # 创建播放列表选择区域
        playlist_select_layout = self.create_playlist_select_area()
        layout.addLayout(playlist_select_layout)
        
        # 创建分割器
        splitter = QSplitter(Qt.Horizontal)
        
        # 创建播放列表
        self.playlist_list = self.create_playlist_list()
        splitter.addWidget(self.playlist_list)
        
        # 创建视频列表
        self.video_list = self.create_video_list()
        splitter.addWidget(self.video_list)
        
        # 设置分割器比例
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)
        
        layout.addWidget(splitter)
        
        # 创建操作按钮区域
        button_layout = self.create_button_area()
        layout.addLayout(button_layout)
    
    def create_playlist_select_area(self):
        """
        创建播放列表选择区域
        
        返回:
            QHBoxLayout: 布局对象
        """
        layout = QHBoxLayout()
        
        # 标签
        label = QLabel("📋 播放列表:")
        label.setFont(QFont("Arial", 10, QFont.Bold))
        layout.addWidget(label)
        
        # 播放列表下拉框（使用ListWidget展示）
        self.playlist_combo = QListWidget()
        self.playlist_combo.setFont(QFont("Arial", 9))
        self.playlist_combo.setMaximumHeight(100)
        self.playlist_combo.itemClicked.connect(self.on_playlist_selected)
        layout.addWidget(self.playlist_combo, 2)
        
        # 新建按钮
        new_button = QPushButton("➕ 新建")
        new_button.setFont(QFont("Arial", 9))
        new_button.clicked.connect(self.on_create_playlist)
        layout.addWidget(new_button)
        
        # 删除按钮
        delete_button = QPushButton("🗑️ 删除")
        delete_button.setFont(QFont("Arial", 9))
        delete_button.clicked.connect(self.on_delete_playlist)
        layout.addWidget(delete_button)
        
        # 重命名按钮
        rename_button = QPushButton("✏️ 重命名")
        rename_button.setFont(QFont("Arial", 9))
        rename_button.clicked.connect(self.on_rename_playlist)
        layout.addWidget(rename_button)
        
        return layout
    
    def create_playlist_list(self):
        """
        创建播放列表（显示播放列表名称）
        
        返回:
            QListWidget: 播放列表控件
        """
        playlist_list = QListWidget()
        playlist_list.setFont(QFont("Arial", 9))
        playlist_list.itemClicked.connect(self.on_playlist_item_clicked)
        playlist_list.setContextMenuPolicy(Qt.CustomContextMenu)
        playlist_list.customContextMenuRequested.connect(self.show_playlist_context_menu)
        return playlist_list
    
    def create_video_list(self):
        """
        创建视频列表
        
        返回:
            QListWidget: 视频列表控件
        """
        video_list = QListWidget()
        video_list.setFont(QFont("Arial", 9))
        video_list.itemClicked.connect(self.on_video_item_clicked)
        video_list.setContextMenuPolicy(Qt.CustomContextMenu)
        video_list.customContextMenuRequested.connect(self.show_video_context_menu)
        return video_list
    
    def create_button_area(self):
        """
        创建操作按钮区域
        
        返回:
            QHBoxLayout: 布局对象
        """
        layout = QHBoxLayout()
        
        # 提示标签
        hint_label = QLabel("💡 提示: 右键点击可显示更多操作")
        hint_label.setStyleSheet("color: #666; font-size: 9pt;")
        layout.addWidget(hint_label)
        
        layout.addStretch()
        
        # 导出按钮
        export_button = QPushButton("📤 导出列表")
        export_button.setFont(QFont("Arial", 9))
        export_button.clicked.connect(self.on_export_playlist)
        layout.addWidget(export_button)
        
        # 导入按钮
        import_button = QPushButton("📥 导入列表")
        import_button.setFont(QFont("Arial", 9))
        import_button.clicked.connect(self.on_import_playlist)
        layout.addWidget(import_button)
        
        return layout
    
    def refresh_playlist_names(self):
        """
        刷新播放列表名称列表
        """
        # 清空列表
        self.playlist_combo.clear()
        self.playlist_list.clear()
        
        # 获取所有播放列表
        playlists = self.playlist_manager.get_all_playlists()
        
        # 添加到列表
        for playlist_name in playlists:
            # 添加到下拉框
            self.playlist_combo.addItem(playlist_name)
            
            # 添加到列表
            item = QListWidgetItem(f"📁 {playlist_name} ({self.playlist_manager.get_playlist_count(playlist_name)})")
            item.setData(Qt.UserRole, playlist_name)
            self.playlist_list.addItem(item)
        
        # 如果有播放列表，默认选中第一个
        if playlists:
            self.playlist_combo.setCurrentRow(0)
            self.current_playlist = playlists[0]
            self.refresh_video_list()
        
        self.logger.info(f"刷新播放列表，共 {len(playlists)} 个")
    
    def refresh_video_list(self):
        """
        刷新当前播放列表的视频列表
        """
        if not self.current_playlist:
            self.video_list.clear()
            return
        
        # 清空视频列表
        self.video_list.clear()
        
        # 获取播放列表中的视频
        videos = self.playlist_manager.get_playlist(self.current_playlist)
        
        # 添加到列表
        for video in videos:
            # 创建列表项
            item = QListWidgetItem()
            
            # 设置文本
            title = video.get('title', '未知标题')
            author = video.get('author', '未知作者')
            added_time = video.get('added_time', '未知时间')
            
            text = f"📺 {title}\n👤 {author}\n📅 {added_time}"
            item.setText(text)
            
            # 保存视频信息
            item.setData(Qt.UserRole, video)
            
            # 添加到列表
            self.video_list.addItem(item)
        
        # 更新状态栏
        self.main_window.update_status(f"播放列表 '{self.current_playlist}' 包含 {len(videos)} 个视频")
    
    def on_playlist_selected(self, item):
        """
        播放列表选择事件处理（下拉框）
        
        参数:
            item (QListWidgetItem): 被选中的项
        """
        self.current_playlist = item.text()
        self.refresh_video_list()
    
    def on_playlist_item_clicked(self, item):
        """
        播放列表项点击事件处理（列表）
        
        参数:
            item (QListWidgetItem): 被点击的项
        """
        playlist_name = item.data(Qt.UserRole)
        self.current_playlist = playlist_name
        self.refresh_video_list()
        
        # 高亮显示选中的播放列表
        # 下拉框也要同步选中
        for i in range(self.playlist_combo.count()):
            if self.playlist_combo.item(i).text() == playlist_name:
                self.playlist_combo.setCurrentRow(i)
                break
    
    def on_video_item_clicked(self, item):
        """
        视频项点击事件处理
        
        参数:
            item (QListWidgetItem): 被点击的项
        """
        video_info = item.data(Qt.UserRole)
        
        if video_info:
            title = video_info.get('title', '未知标题')
            self.main_window.update_status(f"选中视频: {title}")
    
    def on_create_playlist(self):
        """
        新建播放列表按钮点击事件处理
        """
        # 弹出输入对话框
        playlist_name, ok = QInputDialog.getText(
            self,
            '新建播放列表',
            '请输入播放列表名称:'
        )
        
        # 检查用户是否点击了确定
        if ok and playlist_name.strip():
            playlist_name = playlist_name.strip()
            
            # 创建播放列表
            success = self.playlist_manager.create_playlist(playlist_name)
            
            if success:
                # 刷新播放列表
                self.refresh_playlist_names()
                
                # 选中新建的播放列表
                for i in range(self.playlist_combo.count()):
                    if self.playlist_combo.item(i).text() == playlist_name:
                        self.playlist_combo.setCurrentRow(i)
                        break
                
                QMessageBox.information(self, "成功", f"播放列表 '{playlist_name}' 创建成功！")
                self.logger.info(f"创建播放列表: {playlist_name}")
            else:
                QMessageBox.warning(self, "失败", "创建播放列表失败！")
    
    def on_delete_playlist(self):
        """
        删除播放列表按钮点击事件处理
        """
        if not self.current_playlist:
            QMessageBox.warning(self, "提示", "请先选择一个播放列表！")
            return
        
        # 确认对话框
        reply = QMessageBox.question(
            self,
            '确认删除',
            f'确定要删除播放列表 "{self.current_playlist}" 吗？\n此操作不可恢复！',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 删除播放列表
            success = self.playlist_manager.delete_playlist(self.current_playlist)
            
            if success:
                # 刷新播放列表
                self.refresh_playlist_names()
                
                self.current_playlist = None
                self.video_list.clear()
                
                QMessageBox.information(self, "成功", f"播放列表已删除！")
                self.logger.info(f"删除播放列表: {self.current_playlist}")
            else:
                QMessageBox.warning(self, "失败", "删除播放列表失败！")
    
    def on_rename_playlist(self):
        """
        重命名播放列表按钮点击事件处理
        """
        if not self.current_playlist:
            QMessageBox.warning(self, "提示", "请先选择一个播放列表！")
            return
        
        # 弹出输入对话框
        new_name, ok = QInputDialog.getText(
            self,
            '重命名播放列表',
            '请输入新的播放列表名称:',
            text=self.current_playlist
        )
        
        # 检查用户是否点击了确定
        if ok and new_name.strip():
            new_name = new_name.strip()
            
            if new_name == self.current_playlist:
                return
            
            # 重命名播放列表
            success = self.playlist_manager.rename_playlist(self.current_playlist, new_name)
            
            if success:
                # 刷新播放列表
                self.refresh_playlist_names()
                
                # 选中重命名后的播放列表
                for i in range(self.playlist_combo.count()):
                    if self.playlist_combo.item(i).text() == new_name:
                        self.playlist_combo.setCurrentRow(i)
                        break
                
                QMessageBox.information(self, "成功", "播放列表重命名成功！")
                self.logger.info(f"重命名播放列表: {self.current_playlist} -> {new_name}")
            else:
                QMessageBox.warning(self, "失败", "重命名失败！")
    
    def on_export_playlist(self):
        """
        导出播放列表按钮点击事件处理
        """
        if not self.current_playlist:
            QMessageBox.warning(self, "提示", "请先选择一个播放列表！")
            return
        
        # 弹出文件保存对话框
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            '导出播放列表',
            f"{self.current_playlist}.json",
            'JSON 文件 (*.json)'
        )
        
        if file_path:
            # 导出播放列表
            success = self.playlist_manager.export_playlist(self.current_playlist, file_path)
            
            if success:
                QMessageBox.information(self, "成功", f"播放列表已导出到:\n{file_path}")
                self.logger.info(f"导出播放列表: {self.current_playlist} -> {file_path}")
            else:
                QMessageBox.warning(self, "失败", "导出播放列表失败！")
    
    def on_import_playlist(self):
        """
        导入播放列表按钮点击事件处理
        """
        # 弹出文件选择对话框
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            '导入播放列表',
            '',
            'JSON 文件 (*.json)'
        )
        
        if file_path:
            # 导入播放列表
            success = self.playlist_manager.import_playlist(file_path)
            
            if success:
                # 刷新播放列表
                self.refresh_playlist_names()
                
                QMessageBox.information(self, "成功", "播放列表导入成功！")
                self.logger.info(f"导入播放列表: {file_path}")
            else:
                QMessageBox.warning(self, "失败", "导入播放列表失败！")
    
    def show_playlist_context_menu(self, position):
        """
        显示播放列表的右键菜单
        
        参数:
            position (QPoint): 鼠标位置
        """
        # 获取点击的项
        item = self.playlist_list.itemAt(position)
        
        if not item:
            return
        
        # 创建菜单
        menu = QMenu(self)
        
        # 添加菜单项
        rename_action = menu.addAction("✏️ 重命名")
        delete_action = menu.addAction("🗑️ 删除")
        menu.addSeparator()
        export_action = menu.addAction("📤 导出")
        
        # 显示菜单并获取选择的动作
        action = menu.exec_(self.playlist_list.mapToGlobal(position))
        
        # 处理菜单选择
        if action == rename_action:
            self.on_rename_playlist()
        elif action == delete_action:
            self.on_delete_playlist()
        elif action == export_action:
            self.on_export_playlist()
    
    def show_video_context_menu(self, position):
        """
        显示视频项的右键菜单
        
        参数:
            position (QPoint): 鼠标位置
        """
        # 获取点击的项
        item = self.video_list.itemAt(position)
        
        if not item:
            return
        
        # 创建菜单
        menu = QMenu(self)
        
        # 获取视频信息
        video_info = item.data(Qt.UserRole)
        
        # 添加菜单项
        play_action = menu.addAction("▶️ 播放")
        add_download_action = menu.addAction("⬇️ 加入下载")
        menu.addSeparator()
        remove_action = menu.addAction("🗑️ 从列表删除")
        details_action = menu.addAction("ℹ️ 查看详情")
        
        # 显示菜单并获取选择的动作
        action = menu.exec_(self.video_list.mapToGlobal(position))
        
        # 处理菜单选择
        if action == play_action:
            self.on_play_video(video_info)
        elif action == add_download_action:
            self.on_add_to_download(video_info)
        elif action == remove_action:
            self.on_remove_from_list(video_info)
        elif action == details_action:
            self.on_show_details(video_info)
    
    def on_play_video(self, video_info):
        """
        播放视频
        
        参数:
            video_info (dict): 视频信息
        """
        # 打开B站视频页面
        bvid = video_info.get('bvid', '')
        if bvid:
            import webbrowser
            url = f"https://www.bilibili.com/video/{bvid}"
            webbrowser.open(url)
            self.logger.info(f"打开视频: {url}")
        else:
            QMessageBox.warning(self, "提示", "无法打开视频，缺少BV号！")
    
    def on_add_to_download(self, video_info):
        """
        添加到下载队列
        
        参数:
            video_info (dict): 视频信息
        """
        # 切换到下载页面
        self.main_window.tab_widget.setCurrentIndex(1)
        
        # 添加下载任务
        self.main_window.download_widget.add_download_task(video_info)
        
        self.logger.info(f"从播放列表添加视频到下载: {video_info.get('title', '')}")
    
    def on_remove_from_list(self, video_info):
        """
        从播放列表中移除视频
        
        参数:
            video_info (dict): 视频信息
        """
        if not self.current_playlist:
            return
        
        # 确认对话框
        reply = QMessageBox.question(
            self,
            '确认删除',
            f'确定要从播放列表 "{self.current_playlist}" 中删除此视频吗？',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 从播放列表移除
            bvid = video_info.get('bvid', '')
            success = self.playlist_manager.remove_from_playlist(self.current_playlist, bvid)
            
            if success:
                # 刷新视频列表
                self.refresh_video_list()
                
                # 刷新播放列表名称（更新计数）
                self.refresh_playlist_names()
                
                QMessageBox.information(self, "成功", "视频已从列表删除！")
                self.logger.info(f"从播放列表移除视频: {video_info.get('title', '')}")
            else:
                QMessageBox.warning(self, "失败", "删除视频失败！")
    
    def on_show_details(self, video_info):
        """
        显示视频详情
        
        参数:
            video_info (dict): 视频信息
        """
        # 构建详情文本
        detail_text = f"""
        <h3>视频信息</h3>
        <p><b>标题:</b> {video_info.get('title', '未知')}</p>
        <p><b>BV号:</b> {video_info.get('bvid', '未知')}</p>
        <p><b>作者:</b> {video_info.get('author', '未知')}</p>
        <p><b>时长:</b> {video_info.get('duration_formatted', '未知')}</p>
        <p><b>发布时间:</b> {video_info.get('pubdate_formatted', '未知')}</p>
        <p><b>播放量:</b> {video_info.get('view_formatted', '0')}</p>
        <p><b>添加时间:</b> {video_info.get('added_time', '未知')}</p>
        """
        
        QMessageBox.information(self, "视频详情", detail_text)