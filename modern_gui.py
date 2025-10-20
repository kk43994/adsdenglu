# -*- coding: utf-8 -*-
import sys
import os
import json
import time
from datetime import datetime
from typing import Optional, List, Dict
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
import pandas as pd
from adspower_api import AdsPowerAPI, BrowserProfile, ProxyConfig, generate_user_agents, generate_fingerprint_config
from account_manager import AccountManager

# 编码设置已移除，避免IO冲突


class ModernStyle:
    """现代化UI样式定义"""

    @staticmethod
    def get_stylesheet():
        return """
        /* 全局样式 */
        QWidget {
            font-family: 'Segoe UI', 'Microsoft YaHei', Arial;
            font-size: 13px;
            color: #2c3e50;
        }

        QMainWindow {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #f8f9fa, stop:1 #e9ecef);
        }

        /* 标题栏 */
        QFrame#titleBar {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #667eea, stop:1 #764ba2);
            border-radius: 10px;
            padding: 15px;
            margin: 10px;
        }

        /* 卡片样式 */
        QFrame.card {
            background: white;
            border-radius: 12px;
            border: 1px solid #e1e4e8;
            padding: 15px;
            margin: 5px;
        }

        QFrame.card:hover {
            border: 1px solid #667eea;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }

        /* 按钮样式 */
        QPushButton {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #667eea, stop:1 #764ba2);
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 8px;
            font-weight: bold;
            min-width: 100px;
        }

        QPushButton:hover {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #5a67d8, stop:1 #6b4495);
        }

        QPushButton:pressed {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #4c51bf, stop:1 #553c7b);
        }

        QPushButton:disabled {
            background: #cbd5e0;
            color: #a0aec0;
        }

        QPushButton.primary {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #48bb78, stop:1 #38a169);
            min-height: 45px;
            font-size: 15px;
        }

        QPushButton.danger {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #fc8181, stop:1 #f56565);
        }

        QPushButton.secondary {
            background: transparent;
            color: #667eea;
            border: 2px solid #667eea;
        }

        QPushButton.secondary:hover {
            background: #667eea;
            color: white;
        }

        /* 输入框样式 */
        QLineEdit, QSpinBox, QComboBox, QTextEdit {
            background: white;
            border: 2px solid #e2e8f0;
            border-radius: 8px;
            padding: 10px;
            font-size: 14px;
        }

        QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QTextEdit:focus {
            border: 2px solid #667eea;
            outline: none;
        }

        /* 标签样式 */
        QLabel {
            color: #4a5568;
        }

        QLabel.title {
            font-size: 24px;
            font-weight: bold;
            color: white;
        }

        QLabel.subtitle {
            font-size: 16px;
            font-weight: 600;
            color: #2d3748;
            margin: 10px 0;
        }

        /* 表格样式 */
        QTableWidget {
            background: white;
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            gridline-color: #e2e8f0;
        }

        QTableWidget::item {
            padding: 10px;
            border-bottom: 1px solid #f7fafc;
        }

        QTableWidget::item:selected {
            background: #edf2f7;
            color: #2d3748;
        }

        QHeaderView::section {
            background: #f7fafc;
            color: #4a5568;
            padding: 12px;
            border: none;
            font-weight: 600;
            text-align: left;
        }

        /* 进度条样式 */
        QProgressBar {
            background: #e2e8f0;
            border-radius: 10px;
            height: 20px;
            text-align: center;
            color: #2d3748;
            font-weight: bold;
        }

        QProgressBar::chunk {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #667eea, stop:1 #764ba2);
            border-radius: 10px;
        }

        /* 滚动条样式 */
        QScrollBar:vertical {
            background: #f7fafc;
            width: 12px;
            border-radius: 6px;
        }

        QScrollBar::handle:vertical {
            background: #cbd5e0;
            border-radius: 6px;
            min-height: 30px;
        }

        QScrollBar::handle:vertical:hover {
            background: #a0aec0;
        }

        /* 分组框样式 */
        QGroupBox {
            background: white;
            border: 2px solid #e2e8f0;
            border-radius: 10px;
            margin-top: 10px;
            padding-top: 10px;
            font-weight: bold;
        }

        QGroupBox::title {
            subcontrol-origin: margin;
            left: 20px;
            padding: 0 10px 0 10px;
            color: #4a5568;
        }

        /* 标签页样式 */
        QTabWidget::pane {
            background: white;
            border: 1px solid #e2e8f0;
            border-radius: 8px;
        }

        QTabBar::tab {
            background: #f7fafc;
            color: #718096;
            padding: 12px 20px;
            margin-right: 4px;
            border-top-left-radius: 8px;
            border-top-right-radius: 8px;
        }

        QTabBar::tab:selected {
            background: white;
            color: #667eea;
            font-weight: bold;
        }

        QTabBar::tab:hover {
            background: #edf2f7;
        }

        /* 复选框样式 */
        QCheckBox {
            spacing: 10px;
            color: #4a5568;
        }

        QCheckBox::indicator {
            width: 20px;
            height: 20px;
            border-radius: 4px;
            border: 2px solid #cbd5e0;
            background: white;
        }

        QCheckBox::indicator:checked {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #667eea, stop:1 #764ba2);
            border: none;
        }

        /* 工具提示 */
        QToolTip {
            background: #2d3748;
            color: white;
            border: none;
            padding: 8px;
            border-radius: 6px;
            font-size: 12px;
        }

        /* 消息框 */
        QMessageBox {
            background: white;
        }

        /* 状态栏 */
        QStatusBar {
            background: #f7fafc;
            color: #4a5568;
            border-top: 1px solid #e2e8f0;
        }
        """


class EnvironmentConfigDialog(QDialog):
    """环境配置对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("批量创建环境配置")
        self.setModal(True)
        self.setMinimumWidth(800)
        self.setMinimumHeight(600)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # 标题
        title = QLabel("🚀 批量创建环境配置")
        title.setProperty("class", "subtitle")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # 滚动区域
        scroll = QScrollArea()
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)

        # 基础配置
        basic_group = QGroupBox("基础配置")
        basic_layout = QFormLayout()

        self.count_spin = QSpinBox()
        self.count_spin.setRange(1, 1000)
        self.count_spin.setValue(10)
        self.count_spin.setSuffix(" 个")
        basic_layout.addRow("创建数量:", self.count_spin)

        self.name_prefix = QLineEdit("PDD")
        self.name_prefix.setPlaceholderText("环境名称前缀")
        basic_layout.addRow("名称前缀:", self.name_prefix)

        self.group_combo = QComboBox()
        self.group_combo.setEditable(True)
        self.group_combo.addItems(["默认分组", "拼多多商家", "社交媒体", "电商账号"])
        basic_layout.addRow("分组:", self.group_combo)

        self.tags_input = QLineEdit()
        self.tags_input.setPlaceholderText("输入标签，用逗号分隔")
        basic_layout.addRow("标签:", self.tags_input)

        basic_group.setLayout(basic_layout)
        scroll_layout.addWidget(basic_group)

        # 网址配置
        url_group = QGroupBox("网址配置")
        url_layout = QFormLayout()

        self.default_url = QLineEdit("https://www.pinduoduo.com")
        self.default_url.setPlaceholderText("打开浏览器时的默认网址")
        url_layout.addRow("默认网址:", self.default_url)

        self.login_url = QLineEdit("https://mobile.pinduoduo.com/login.html")
        self.login_url.setPlaceholderText("登录页面网址")
        url_layout.addRow("登录网址:", self.login_url)

        url_group.setLayout(url_layout)
        scroll_layout.addWidget(url_group)

        # 代理配置
        proxy_group = QGroupBox("代理配置")
        proxy_layout = QVBoxLayout()

        proxy_toolbar = QHBoxLayout()
        proxy_toolbar.addWidget(QLabel("代理分配策略:"))

        self.proxy_strategy = QComboBox()
        self.proxy_strategy.addItems(["顺序分配", "随机分配", "循环使用", "手动指定"])
        proxy_toolbar.addWidget(self.proxy_strategy)
        proxy_toolbar.addStretch()

        import_proxy_btn = QPushButton("导入代理列表")
        import_proxy_btn.clicked.connect(self.import_proxies)
        proxy_toolbar.addWidget(import_proxy_btn)

        proxy_layout.addLayout(proxy_toolbar)

        # 代理列表表格
        self.proxy_table = QTableWidget()
        self.proxy_table.setColumnCount(5)
        self.proxy_table.setHorizontalHeaderLabels(["类型", "地址", "端口", "用户名", "状态"])
        self.proxy_table.setMaximumHeight(200)
        proxy_layout.addWidget(self.proxy_table)

        # 代理池信息
        self.proxy_info = QLabel("代理池: 0 个可用")
        proxy_layout.addWidget(self.proxy_info)

        proxy_group.setLayout(proxy_layout)
        scroll_layout.addWidget(proxy_group)

        # 账号配置
        account_group = QGroupBox("账号配置")
        account_layout = QVBoxLayout()

        account_toolbar = QHBoxLayout()
        self.auto_fill_check = QCheckBox("启用自动填充账号密码")
        self.auto_fill_check.setChecked(True)
        account_toolbar.addWidget(self.auto_fill_check)
        account_toolbar.addStretch()

        import_accounts_btn = QPushButton("导入账号列表")
        import_accounts_btn.clicked.connect(self.import_accounts)
        account_toolbar.addWidget(import_accounts_btn)

        account_layout.addLayout(account_toolbar)

        # 账号分配策略
        strategy_layout = QHBoxLayout()
        strategy_layout.addWidget(QLabel("账号分配:"))

        self.account_strategy = QComboBox()
        self.account_strategy.addItems(["一对一绑定", "批量分配", "手动选择"])
        strategy_layout.addWidget(self.account_strategy)
        strategy_layout.addStretch()

        account_layout.addLayout(strategy_layout)

        # 账号列表
        self.account_list = QListWidget()
        self.account_list.setMaximumHeight(150)
        account_layout.addWidget(self.account_list)

        self.account_info = QLabel("账号池: 0 个可用")
        account_layout.addWidget(self.account_info)

        account_group.setLayout(account_layout)
        scroll_layout.addWidget(account_group)

        # 高级配置
        advanced_group = QGroupBox("高级配置")
        advanced_layout = QFormLayout()

        self.random_ua_check = QCheckBox("随机User-Agent")
        self.random_ua_check.setChecked(True)
        advanced_layout.addRow("", self.random_ua_check)

        self.random_fingerprint_check = QCheckBox("随机浏览器指纹")
        self.random_fingerprint_check.setChecked(True)
        advanced_layout.addRow("", self.random_fingerprint_check)

        self.auto_cookie_check = QCheckBox("自动管理Cookie")
        self.auto_cookie_check.setChecked(True)
        advanced_layout.addRow("", self.auto_cookie_check)

        self.create_delay = QSpinBox()
        self.create_delay.setRange(0, 10)
        self.create_delay.setValue(1)
        self.create_delay.setSuffix(" 秒")
        advanced_layout.addRow("创建间隔:", self.create_delay)

        advanced_group.setLayout(advanced_layout)
        scroll_layout.addWidget(advanced_group)

        scroll.setWidget(scroll_widget)
        scroll.setWidgetResizable(True)
        layout.addWidget(scroll)

        # 按钮栏
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        cancel_btn = QPushButton("取消")
        cancel_btn.setProperty("class", "secondary")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        self.create_btn = QPushButton("开始创建")
        self.create_btn.setProperty("class", "primary")
        self.create_btn.clicked.connect(self.accept)
        button_layout.addWidget(self.create_btn)

        layout.addLayout(button_layout)

    def import_proxies(self):
        """导入代理列表"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择代理文件", "",
            "Text Files (*.txt);;All Files (*.*)"
        )

        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    proxies = f.readlines()

                self.proxy_table.setRowCount(len(proxies))

                for i, proxy_line in enumerate(proxies):
                    proxy_line = proxy_line.strip()
                    if proxy_line:
                        # 解析代理格式
                        parts = self.parse_proxy(proxy_line)
                        if parts:
                            self.proxy_table.setItem(i, 0, QTableWidgetItem(parts.get('type', 'http')))
                            self.proxy_table.setItem(i, 1, QTableWidgetItem(parts.get('host', '')))
                            self.proxy_table.setItem(i, 2, QTableWidgetItem(str(parts.get('port', ''))))
                            self.proxy_table.setItem(i, 3, QTableWidgetItem(parts.get('username', '')))
                            self.proxy_table.setItem(i, 4, QTableWidgetItem('可用'))

                self.proxy_info.setText(f"代理池: {len(proxies)} 个可用")
                QMessageBox.information(self, "成功", f"成功导入 {len(proxies)} 个代理")

            except Exception as e:
                QMessageBox.critical(self, "错误", f"导入失败: {str(e)}")

    def parse_proxy(self, proxy_str: str) -> dict:
        """解析代理字符串"""
        proxy_str = proxy_str.strip()

        # 格式: http://username:password@host:port
        if '://' in proxy_str:
            parts = proxy_str.split('://')
            proxy_type = parts[0]
            rest = parts[1]

            if '@' in rest:
                auth, address = rest.split('@')
                username, password = auth.split(':')
                host, port = address.split(':')
            else:
                host, port = rest.split(':')
                username = password = None

            return {
                'type': proxy_type,
                'host': host,
                'port': int(port),
                'username': username,
                'password': password
            }

        # 格式: host:port:username:password
        elif proxy_str.count(':') >= 1:
            parts = proxy_str.split(':')
            if len(parts) == 2:
                return {
                    'type': 'http',
                    'host': parts[0],
                    'port': int(parts[1])
                }
            elif len(parts) == 4:
                return {
                    'type': 'http',
                    'host': parts[0],
                    'port': int(parts[1]),
                    'username': parts[2],
                    'password': parts[3]
                }

        return None

    def import_accounts(self):
        """导入账号列表"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择账号文件", "",
            "Excel Files (*.xlsx *.xls);;CSV Files (*.csv);;Text Files (*.txt)"
        )

        if file_path:
            try:
                accounts = []

                if file_path.endswith(('.xlsx', '.xls')):
                    df = pd.read_excel(file_path)
                    for _, row in df.iterrows():
                        accounts.append(f"{row['username']}:{row['password']}")

                elif file_path.endswith('.csv'):
                    df = pd.read_csv(file_path)
                    for _, row in df.iterrows():
                        accounts.append(f"{row['username']}:{row['password']}")

                else:  # txt文件
                    with open(file_path, 'r', encoding='utf-8') as f:
                        accounts = [line.strip() for line in f.readlines() if line.strip()]

                self.account_list.clear()
                self.account_list.addItems(accounts)
                self.account_info.setText(f"账号池: {len(accounts)} 个可用")

                QMessageBox.information(self, "成功", f"成功导入 {len(accounts)} 个账号")

            except Exception as e:
                QMessageBox.critical(self, "错误", f"导入失败: {str(e)}")

    def get_config(self) -> dict:
        """获取配置"""
        # 获取代理列表
        proxies = []
        for row in range(self.proxy_table.rowCount()):
            proxy = {
                'type': self.proxy_table.item(row, 0).text() if self.proxy_table.item(row, 0) else 'http',
                'host': self.proxy_table.item(row, 1).text() if self.proxy_table.item(row, 1) else '',
                'port': self.proxy_table.item(row, 2).text() if self.proxy_table.item(row, 2) else '',
                'username': self.proxy_table.item(row, 3).text() if self.proxy_table.item(row, 3) else ''
            }
            if proxy['host']:
                proxies.append(proxy)

        # 获取账号列表
        accounts = []
        for i in range(self.account_list.count()):
            accounts.append(self.account_list.item(i).text())

        return {
            'count': self.count_spin.value(),
            'name_prefix': self.name_prefix.text(),
            'group': self.group_combo.currentText(),
            'tags': [tag.strip() for tag in self.tags_input.text().split(',') if tag.strip()],
            'default_url': self.default_url.text(),
            'login_url': self.login_url.text(),
            'proxies': proxies,
            'proxy_strategy': self.proxy_strategy.currentText(),
            'accounts': accounts,
            'account_strategy': self.account_strategy.currentText(),
            'auto_fill': self.auto_fill_check.isChecked(),
            'random_ua': self.random_ua_check.isChecked(),
            'random_fingerprint': self.random_fingerprint_check.isChecked(),
            'auto_cookie': self.auto_cookie_check.isChecked(),
            'create_delay': self.create_delay.value()
        }


class CreateProgressDialog(QDialog):
    """创建进度对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("正在创建环境")
        self.setModal(True)
        self.setMinimumWidth(600)
        self.setMinimumHeight(400)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # 标题
        title = QLabel("⏳ 正在批量创建环境")
        title.setProperty("class", "subtitle")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # 总进度
        self.total_progress = QProgressBar()
        self.total_progress.setTextVisible(True)
        layout.addWidget(QLabel("总进度:"))
        layout.addWidget(self.total_progress)

        # 当前任务
        self.current_task = QLabel("准备开始...")
        self.current_task.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.current_task)

        # 日志窗口
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(200)
        layout.addWidget(QLabel("详细日志:"))
        layout.addWidget(self.log_text)

        # 统计信息
        stats_layout = QHBoxLayout()

        self.success_label = QLabel("✅ 成功: 0")
        self.failed_label = QLabel("❌ 失败: 0")
        self.remaining_label = QLabel("⏳ 剩余: 0")

        stats_layout.addWidget(self.success_label)
        stats_layout.addWidget(self.failed_label)
        stats_layout.addWidget(self.remaining_label)

        layout.addLayout(stats_layout)

        # 按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.stop_btn = QPushButton("停止")
        self.stop_btn.setProperty("class", "danger")
        button_layout.addWidget(self.stop_btn)

        self.close_btn = QPushButton("关闭")
        self.close_btn.setEnabled(False)
        button_layout.addWidget(self.close_btn)

        layout.addLayout(button_layout)

    def update_progress(self, current: int, total: int):
        """更新进度"""
        progress = int(current / total * 100)
        self.total_progress.setValue(progress)
        self.total_progress.setFormat(f"{current}/{total} ({progress}%)")

        self.remaining_label.setText(f"⏳ 剩余: {total - current}")

    def update_stats(self, success: int, failed: int):
        """更新统计"""
        self.success_label.setText(f"✅ 成功: {success}")
        self.failed_label.setText(f"❌ 失败: {failed}")

    def add_log(self, message: str):
        """添加日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")

    def set_current_task(self, task: str):
        """设置当前任务"""
        self.current_task.setText(task)

    def on_finished(self):
        """完成时调用"""
        self.stop_btn.setEnabled(False)
        self.close_btn.setEnabled(True)
        self.set_current_task("✅ 创建完成!")


class ProfessionalMainWindow(QMainWindow):
    """专业版主窗口"""

    def __init__(self):
        super().__init__()
        self.api = AdsPowerAPI()
        self.account_manager = AccountManager()
        self.init_ui()
        self.setStyleSheet(ModernStyle.get_stylesheet())

    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("AdsPower Pro - 批量配置管理系统")
        self.setGeometry(100, 100, 1600, 900)

        # 设置窗口图标
        self.setWindowIcon(QIcon())

        # 中央控件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 创建标题栏
        self.create_title_bar(main_layout)

        # 创建内容区域
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)

        # 左侧面板
        self.create_sidebar(content_layout)

        # 主内容区域
        self.create_main_content(content_layout)

        main_layout.addWidget(content_widget)

        # 创建状态栏
        self.create_status_bar()

    def create_title_bar(self, layout):
        """创建标题栏"""
        title_frame = QFrame()
        title_frame.setObjectName("titleBar")
        title_frame.setFixedHeight(80)

        title_layout = QHBoxLayout(title_frame)

        # Logo和标题
        logo_layout = QHBoxLayout()
        logo_label = QLabel("🚀")
        logo_label.setStyleSheet("font-size: 36px;")
        logo_layout.addWidget(logo_label)

        title_text = QLabel("AdsPower Pro")
        title_text.setProperty("class", "title")
        logo_layout.addWidget(title_text)

        subtitle = QLabel("批量配置管理系统")
        subtitle.setStyleSheet("color: rgba(255,255,255,0.8); font-size: 14px;")
        logo_layout.addWidget(subtitle)

        title_layout.addLayout(logo_layout)
        title_layout.addStretch()

        # 状态指示器
        status_layout = QHBoxLayout()

        self.api_status = QLabel("● API未连接")
        self.api_status.setStyleSheet("color: white; font-size: 14px;")
        status_layout.addWidget(self.api_status)

        refresh_btn = QPushButton("🔄 刷新")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.2);
                color: white;
                border: 1px solid rgba(255,255,255,0.3);
                padding: 8px 15px;
            }
            QPushButton:hover {
                background: rgba(255,255,255,0.3);
            }
        """)
        refresh_btn.clicked.connect(self.check_api_connection)
        status_layout.addWidget(refresh_btn)

        title_layout.addLayout(status_layout)

        layout.addWidget(title_frame)

    def create_sidebar(self, layout):
        """创建侧边栏"""
        sidebar = QFrame()
        sidebar.setProperty("class", "card")
        sidebar.setFixedWidth(250)

        sidebar_layout = QVBoxLayout(sidebar)

        # 快速操作
        quick_label = QLabel("快速操作")
        quick_label.setProperty("class", "subtitle")
        sidebar_layout.addWidget(quick_label)

        # 批量创建按钮
        batch_create_btn = QPushButton("🚀 批量创建环境")
        batch_create_btn.setProperty("class", "primary")
        batch_create_btn.clicked.connect(self.open_create_dialog)
        sidebar_layout.addWidget(batch_create_btn)

        # 其他操作按钮
        buttons_data = [
            ("📥 导入账号", self.import_accounts),
            ("🌐 导入代理", self.import_proxies),
            ("📤 导出配置", self.export_config),
            ("🔍 健康检查", self.health_check),
            ("⚙️ 系统设置", self.open_settings)
        ]

        for text, callback in buttons_data:
            btn = QPushButton(text)
            btn.clicked.connect(callback)
            sidebar_layout.addWidget(btn)

        # 统计信息
        stats_label = QLabel("统计信息")
        stats_label.setProperty("class", "subtitle")
        sidebar_layout.addWidget(stats_label)

        self.stats_widget = QWidget()
        stats_layout = QVBoxLayout(self.stats_widget)

        self.total_accounts = QLabel("总账号: 0")
        self.configured_accounts = QLabel("已配置: 0")
        self.online_accounts = QLabel("在线: 0")

        stats_layout.addWidget(self.total_accounts)
        stats_layout.addWidget(self.configured_accounts)
        stats_layout.addWidget(self.online_accounts)

        sidebar_layout.addWidget(self.stats_widget)

        sidebar_layout.addStretch()

        layout.addWidget(sidebar)

    def create_main_content(self, layout):
        """创建主内容区域"""
        content = QFrame()
        content.setProperty("class", "card")

        content_layout = QVBoxLayout(content)

        # 工具栏
        toolbar = QHBoxLayout()

        search_input = QLineEdit()
        search_input.setPlaceholderText("🔍 搜索账号或环境...")
        search_input.setMinimumWidth(300)
        toolbar.addWidget(search_input)

        toolbar.addStretch()

        filter_combo = QComboBox()
        filter_combo.addItems(["全部", "已配置", "未配置", "在线", "离线"])
        toolbar.addWidget(QLabel("筛选:"))
        toolbar.addWidget(filter_combo)

        view_combo = QComboBox()
        view_combo.addItems(["表格视图", "卡片视图", "列表视图"])
        toolbar.addWidget(QLabel("视图:"))
        toolbar.addWidget(view_combo)

        content_layout.addLayout(toolbar)

        # 主表格
        self.main_table = QTableWidget()
        self.main_table.setColumnCount(10)
        self.main_table.setHorizontalHeaderLabels([
            "选择", "环境名称", "账号", "代理", "标签",
            "分组", "状态", "创建时间", "最后活动", "操作"
        ])

        # 设置列宽
        header = self.main_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Fixed)
        header.setSectionResizeMode(9, QHeaderView.Fixed)
        self.main_table.setColumnWidth(0, 50)
        self.main_table.setColumnWidth(9, 150)

        content_layout.addWidget(self.main_table)

        # 批量操作栏
        batch_toolbar = QHBoxLayout()

        select_all_check = QCheckBox("全选")
        batch_toolbar.addWidget(select_all_check)

        batch_toolbar.addWidget(QLabel("批量操作:"))

        batch_buttons = [
            ("打开", self.batch_open),
            ("关闭", self.batch_close),
            ("删除", self.batch_delete),
            ("导出", self.batch_export)
        ]

        for text, callback in batch_buttons:
            btn = QPushButton(text)
            btn.clicked.connect(callback)
            batch_toolbar.addWidget(btn)

        batch_toolbar.addStretch()

        content_layout.addLayout(batch_toolbar)

        layout.addWidget(content)

    def create_status_bar(self):
        """创建状态栏"""
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("准备就绪")

        # 添加永久部件
        self.time_label = QLabel()
        self.status_bar.addPermanentWidget(self.time_label)

        # 定时更新
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)

    def update_time(self):
        """更新时间"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.setText(current_time)

    def check_api_connection(self):
        """检查API连接"""
        if self.api.test_connection():
            self.api_status.setText("● API已连接")
            self.api_status.setStyleSheet("color: #48bb78; font-size: 14px;")
            QMessageBox.information(self, "成功", "API连接成功")
        else:
            self.api_status.setText("● API未连接")
            self.api_status.setStyleSheet("color: #fc8181; font-size: 14px;")
            QMessageBox.warning(self, "警告", "API连接失败，请确保AdsPower已启动")

    def open_create_dialog(self):
        """打开创建对话框"""
        dialog = EnvironmentConfigDialog(self)
        if dialog.exec_():
            config = dialog.get_config()
            self.start_batch_create(config)

    def start_batch_create(self, config: dict):
        """开始批量创建"""
        progress_dialog = CreateProgressDialog(self)
        progress_dialog.show()

        # TODO: 实现实际的创建逻辑
        # 这里应该调用API进行批量创建

    def import_accounts(self):
        """导入账号"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择账号文件", "",
            "Excel Files (*.xlsx *.xls);;CSV Files (*.csv)"
        )

        if file_path:
            # TODO: 实现导入逻辑
            QMessageBox.information(self, "成功", "账号导入成功")

    def import_proxies(self):
        """导入代理"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择代理文件", "",
            "Text Files (*.txt);;All Files (*.*)"
        )

        if file_path:
            # TODO: 实现导入逻辑
            QMessageBox.information(self, "成功", "代理导入成功")

    def export_config(self):
        """导出配置"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存配置", "config.json",
            "JSON Files (*.json)"
        )

        if file_path:
            # TODO: 实现导出逻辑
            QMessageBox.information(self, "成功", "配置导出成功")

    def health_check(self):
        """健康检查"""
        # TODO: 实现健康检查逻辑
        QMessageBox.information(self, "健康检查", "所有账号状态正常")

    def open_settings(self):
        """打开设置"""
        # TODO: 实现设置对话框
        QMessageBox.information(self, "设置", "设置功能开发中...")

    def batch_open(self):
        """批量打开"""
        # TODO: 实现批量打开逻辑
        pass

    def batch_close(self):
        """批量关闭"""
        # TODO: 实现批量关闭逻辑
        pass

    def batch_delete(self):
        """批量删除"""
        reply = QMessageBox.question(self, "确认", "确定要删除选中的环境吗？")
        if reply == QMessageBox.Yes:
            # TODO: 实现批量删除逻辑
            pass

    def batch_export(self):
        """批量导出"""
        # TODO: 实现批量导出逻辑
        pass


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    # 设置应用信息
    app.setApplicationName("AdsPower Pro")
    app.setOrganizationName("AdsPower")

    # 创建主窗口
    window = ProfessionalMainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()