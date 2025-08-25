from PyQt5.QtWidgets import (QDialog, QLabel, QLineEdit, QPushButton,
                             QVBoxLayout, QHBoxLayout, QMessageBox, QSpacerItem,
                             QSizePolicy)
from PyQt5.QtCore import Qt
from database import login_user, register_user


class LoginDialog(QDialog):
    # 鲜艳色彩方案
    PRIMARY_COLOR = "#2563eb"  # 亮蓝色主色调
    SECONDARY_COLOR = "#ec4899"  # 粉红色辅助色
    ACCENT_COLOR = "#f59e0b"    # 橙色强调色
    LIGHT_COLOR = "#f8fafc"     # 浅色背景
    DARK_COLOR = "#0f172a"      # 深色文本
    BORDER_COLOR = "#94a3b8"    # 边框色

    def __init__(self):
        super().__init__()
        self.user_id = None
        self.username = None
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("用户登录")
        self.setMinimumSize(450, 380)
        self.resize(550, 450)

        # 窗口基础设置
        self.setWindowFlags(Qt.Window | Qt.WindowTitleHint |
                           Qt.WindowMaximizeButtonHint | Qt.WindowCloseButtonHint)
        self.setSizeGripEnabled(True)

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {self.LIGHT_COLOR};
                border-radius: 18px;
                border: 1px solid {self.BORDER_COLOR};
            }}
            QLabel#titleLabel {{
                color: {self.PRIMARY_COLOR};
                font-size: 28px;
                font-weight: bold;
                text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
            }}
            QLabel {{
                color: {self.DARK_COLOR};
                font-size: 15px;
                font-weight: 500;
            }}
            QLineEdit {{
                padding: 12px 16px;
                border: 2px solid {self.BORDER_COLOR};
                border-radius: 10px;
                background-color: white;
                font-size: 16px;
                color: {self.DARK_COLOR};
                box-shadow: inset 0 1px 2px rgba(0,0,0,0.05);
            }}
            QLineEdit:focus {{
                border-color: {self.ACCENT_COLOR};
                outline: none;
                box-shadow: 0 0 0 3px rgba(245, 158, 11, 0.2);
            }}
            QPushButton {{
                background-color: {self.PRIMARY_COLOR};
                color: white;
                border-radius: 12px;
                padding: 12px 24px;
                font-size: 16px;
                font-weight: 600;
                border: none;
                box-shadow: 0 4px 6px rgba(37, 99, 235, 0.2);
            }}
            QPushButton:hover {{
                background-color: #1d4ed8;
                transform: translateY(-2px);
                box-shadow: 0 6px 8px rgba(37, 99, 235, 0.3);
            }}
            QPushButton:pressed {{
                background-color: {self.ACCENT_COLOR};
                transform: translateY(0);
                box-shadow: 0 2px 4px rgba(245, 158, 11, 0.2);
            }}
        """)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(50, 50, 50, 50)
        main_layout.setSpacing(30)

        main_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))

        title_label = QLabel("人脸识别系统 - 登录")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        main_layout.addWidget(title_label)

        # 用户名布局
        username_layout = QHBoxLayout()
        username_label = QLabel("用户名:")
        username_label.setFixedWidth(80)
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("请输入用户名")
        self.username_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        username_layout.addWidget(username_label)
        username_layout.addWidget(self.username_input)
        main_layout.addLayout(username_layout)

        # 密码布局
        password_layout = QHBoxLayout()
        password_label = QLabel("密码:")
        password_label.setFixedWidth(80)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("请输入密码")
        self.password_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)
        main_layout.addLayout(password_layout)

        # 按钮布局
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(25)
        self.register_btn = QPushButton("注册账号")
        self.register_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {self.SECONDARY_COLOR};
                border: 2px solid {self.SECONDARY_COLOR};
                border-radius: 12px;
                padding: 12px 24px;
                box-shadow: none;
            }}
            QPushButton:hover {{
                background-color: {self.SECONDARY_COLOR};
                color: white;
                transform: translateY(-2px);
                box-shadow: 0 6px 8px rgba(236, 72, 153, 0.2);
            }}
            QPushButton:pressed {{
                background-color: #db2777;
                transform: translateY(0);
            }}
        """)
        self.login_btn = QPushButton("登录")
        self.register_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.login_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        btn_layout.addWidget(self.register_btn)
        btn_layout.addWidget(self.login_btn)
        main_layout.addLayout(btn_layout)

        main_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))
        self.setLayout(main_layout)

        self.register_btn.clicked.connect(self.show_register_dialog)
        self.login_btn.clicked.connect(self.login)

    def resizeEvent(self, event):
        title_label = self.findChild(QLabel, "titleLabel")
        if title_label:
            font_size = int(self.width() * 0.05)
            font_size = max(28, min(36, font_size))
            title_font = title_label.font()
            title_font.setPointSize(font_size)
            title_label.setFont(title_font)

        widgets = [self.username_input, self.password_input, self.register_btn, self.login_btn]
        for widget in widgets:
            height = int(self.height() * 0.08)
            height = max(45, min(65, height))
            widget.setMinimumHeight(height)

        super().resizeEvent(event)

    def login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        if not username or not password:
            QMessageBox.warning(self, "输入错误", "用户名和密码不能为空")
            return
        success, msg, user_id = login_user(username, password)
        if success:
            self.user_id = user_id
            self.username = username
            QMessageBox.information(self, "登录成功", msg)
            self.accept()
        else:
            QMessageBox.warning(self, "登录失败", msg)

    def show_register_dialog(self):
        register_dialog = RegisterDialog(self)
        register_dialog.exec_()


class RegisterDialog(QDialog):
    # 鲜艳色彩方案保持一致
    PRIMARY_COLOR = "#2563eb"
    SECONDARY_COLOR = "#ec4899"
    ACCENT_COLOR = "#f59e0b"
    LIGHT_COLOR = "#f8fafc"
    DARK_COLOR = "#0f172a"
    BORDER_COLOR = "#94a3b8"

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setParent(parent)
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("用户注册")
        self.setMinimumSize(450, 430)
        self.resize(550, 500)

        self.setWindowFlags(Qt.Window | Qt.WindowTitleHint |
                           Qt.WindowCloseButtonHint | Qt.WindowMaximizeButtonHint)
        self.setSizeGripEnabled(True)

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {self.LIGHT_COLOR};
                border-radius: 18px;
                border: 1px solid {self.BORDER_COLOR};
            }}
            QLabel#titleLabel {{
                color: {self.SECONDARY_COLOR};
                font-size: 28px;
                font-weight: bold;
                text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
            }}
            QLabel {{
                color: {self.DARK_COLOR};
                font-size: 15px;
                font-weight: 500;
            }}
            QLineEdit {{
                padding: 12px 16px;
                border: 2px solid {self.BORDER_COLOR};
                border-radius: 10px;
                background-color: white;
                font-size: 16px;
                box-shadow: inset 0 1px 2px rgba(0,0,0,0.05);
            }}
            QLineEdit:focus {{
                border-color: {self.ACCENT_COLOR};
                outline: none;
                box-shadow: 0 0 0 3px rgba(245, 158, 11, 0.2);
            }}
            QPushButton {{
                background-color: {self.SECONDARY_COLOR};
                color: white;
                border-radius: 12px;
                padding: 12px 24px;
                font-size: 16px;
                font-weight: 600;
                border: none;
                box-shadow: 0 4px 6px rgba(236, 72, 153, 0.2);
            }}
            QPushButton:hover {{
                background-color: #db2777;
                transform: translateY(-2px);
                box-shadow: 0 6px 8px rgba(236, 72, 153, 0.3);
            }}
            QPushButton:pressed {{
                background-color: {self.ACCENT_COLOR};
                transform: translateY(0);
                box-shadow: 0 2px 4px rgba(245, 158, 11, 0.2);
            }}
        """)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(50, 50, 50, 50)
        main_layout.setSpacing(25)

        main_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))

        title_label = QLabel("注册新账号")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        main_layout.addWidget(title_label)

        # 用户名布局
        username_layout = QHBoxLayout()
        username_label = QLabel("用户名:")
        username_label.setFixedWidth(80)
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("请设置用户名")
        self.username_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        username_layout.addWidget(username_label)
        username_layout.addWidget(self.username_input)
        main_layout.addLayout(username_layout)

        # 密码布局
        password_layout = QHBoxLayout()
        password_label = QLabel("密码:")
        password_label.setFixedWidth(80)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("请设置密码")
        self.password_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)
        main_layout.addLayout(password_layout)

        # 确认密码布局
        confirm_layout = QHBoxLayout()
        confirm_label = QLabel("确认密码:")
        confirm_label.setFixedWidth(80)
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setPlaceholderText("请确认密码")
        self.confirm_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        confirm_layout.addWidget(confirm_label)
        confirm_layout.addWidget(self.confirm_input)
        main_layout.addLayout(confirm_layout)

        # 按钮布局
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(25)
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {self.PRIMARY_COLOR};
                border: 2px solid {self.PRIMARY_COLOR};
                border-radius: 12px;
                padding: 12px 24px;
                box-shadow: none;
            }}
            QPushButton:hover {{
                background-color: {self.PRIMARY_COLOR};
                color: white;
                transform: translateY(-2px);
                box-shadow: 0 6px 8px rgba(37, 99, 235, 0.2);
            }}
            QPushButton:pressed {{
                background-color: #1d4ed8;
                transform: translateY(0);
            }}
        """)
        self.register_btn = QPushButton("注册")
        self.cancel_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.register_btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        btn_layout.addWidget(self.cancel_btn)
        btn_layout.addWidget(self.register_btn)
        main_layout.addLayout(btn_layout)

        main_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))
        self.setLayout(main_layout)

        self.register_btn.clicked.connect(self.register)
        self.cancel_btn.clicked.connect(self.reject)

    def resizeEvent(self, event):
        title_label = self.findChild(QLabel, "titleLabel")
        if title_label:
            font_size = int(self.width() * 0.05)
            font_size = max(28, min(36, font_size))
            title_font = title_label.font()
            title_font.setPointSize(font_size)
            title_label.setFont(title_font)

        widgets = [self.username_input, self.password_input, self.confirm_input,
                   self.register_btn, self.cancel_btn]
        for widget in widgets:
            height = int(self.height() * 0.07)
            height = max(45, min(65, height))
            widget.setMinimumHeight(height)

        super().resizeEvent(event)

    def register(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        confirm = self.confirm_input.text().strip()
        if not username or not password or not confirm:
            QMessageBox.warning(self, "输入错误", "所有字段不能为空")
            return
        if password != confirm:
            QMessageBox.warning(self, "输入错误", "两次输入的密码不一致")
            return
        success, msg, _ = register_user(username, password)
        if success:
            QMessageBox.information(self, "注册成功", msg)
            self.accept()
        else:
            QMessageBox.warning(self, "注册失败", msg)

    def closeEvent(self, event):
        event.accept()