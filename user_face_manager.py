import sys
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QTableWidget, QTableWidgetItem,
                             QPushButton, QVBoxLayout, QHBoxLayout, QWidget, QMessageBox,
                             QSplitter, QHeaderView, QLabel)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from db_manager import DBManager  # 你之前写的数据库管理模块


class UserFaceManager(QMainWindow):
    def __init__(self):
        super().__init__()

        # 颜色主题
        self.primary_color = "#6a0dad"  # 紫色
        self.secondary_color = "#7f00ff"  # 紫色渐变起点
        self.accent_color = "#e100ff"  # 紫色渐变终点
        self.background_color = "#f9f7ff"  # 淡紫白
        self.table_header_color = "#6a0dad"
        self.table_alternate_color = "#ede9ff"

        self.current_user_id = None
        self.db = DBManager()

        self.init_ui()
        self.load_user_data()

    def format_register_time(self, ts):
        """
        统一格式化注册时间
        支持字符串（带毫秒或不带毫秒），时间戳等类型
        返回格式化后的字符串，格式：YYYY-MM-DD HH:mm:ss
        """
        try:
            if isinstance(ts, str):
                # 去掉毫秒部分，兼容如 "2025-08-03 11:09:23.123456"
                ts = ts.split('.')[0]
                dt = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
            elif isinstance(ts, (int, float)):
                dt = datetime.fromtimestamp(ts)
            else:
                return str(ts)
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            return str(ts)

    def init_ui(self):
        self.setWindowTitle("账号与人脸数据管理")
        self.setGeometry(200, 100, 1000, 600)
        self.setMinimumSize(900, 500)

        font = QFont("SimHei", 10)
        self.setFont(font)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        splitter = QSplitter(Qt.Horizontal)

        # 用户区域
        user_widget = QWidget()
        user_layout = QVBoxLayout(user_widget)
        user_layout.setContentsMargins(0, 0, 0, 0)

        user_label = QLabel("账号列表")
        user_label.setStyleSheet(f"""
            color: {self.primary_color};
            font-size: 20px;
            font-weight: 900;
            letter-spacing: 1.5px;
            text-shadow: 1px 1px 3px #b19cd9;
        """)
        user_layout.addWidget(user_label)

        self.user_table = QTableWidget()
        self.user_table.setColumnCount(3)
        self.user_table.setHorizontalHeaderLabels(["ID", "用户名", "注册时间"])
        self.user_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.user_table.verticalHeader().setVisible(False)
        self.user_table.setAlternatingRowColors(True)
        self.user_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.user_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.user_table.cellClicked.connect(self.on_user_selected)

        self.user_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {self.background_color};
                alternate-background-color: {self.table_alternate_color};
                border: 1px solid #b19cd9;
                border-radius: 8px;
                gridline-color: #b19cd9;
                font-size: 13px;
            }}
            QHeaderView::section {{
                background-color: {self.table_header_color};
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
                font-size: 14px;
            }}
            QTableWidget::item:selected {{
                background-color: #cbb6ff;
                color: #3b006e;
            }}
        """)
        user_layout.addWidget(self.user_table)
        splitter.addWidget(user_widget)

        # 人脸数据区域
        face_widget = QWidget()
        face_layout = QVBoxLayout(face_widget)
        face_layout.setContentsMargins(0, 0, 0, 0)

        self.face_label = QLabel("人脸数据 (请先选择账号)")
        self.face_label.setStyleSheet(f"""
            color: {self.primary_color};
            font-size: 20px;
            font-weight: 900;
            letter-spacing: 1.5px;
            text-shadow: 1px 1px 3px #b19cd9;
        """)
        face_layout.addWidget(self.face_label)

        self.face_table = QTableWidget()
        self.face_table.setColumnCount(4)
        self.face_table.setHorizontalHeaderLabels(["ID", "姓名", "绑定时间", "操作"])
        self.face_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.face_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.face_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.face_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Fixed)
        self.face_table.verticalHeader().setVisible(False)
        self.face_table.setAlternatingRowColors(True)
        self.face_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.face_table.setEditTriggers(QTableWidget.NoEditTriggers)

        self.face_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {self.background_color};
                alternate-background-color: {self.table_alternate_color};
                border: 1px solid #b19cd9;
                border-radius: 8px;
                gridline-color: #b19cd9;
                font-size: 13px;
            }}
            QHeaderView::section {{
                background-color: {self.table_header_color};
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
                font-size: 14px;
            }}
            QTableWidget::item:selected {{
                background-color: #cbb6ff;
                color: #3b006e;
            }}
        """)
        face_layout.addWidget(self.face_table)
        splitter.addWidget(face_widget)

        splitter.setSizes([300, 700])

        # 按钮区域
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.refresh_btn = QPushButton("刷新数据")
        self.refresh_btn.setMinimumHeight(36)
        self.refresh_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                            stop:0 {self.secondary_color}, stop:1 {self.accent_color});
                color: white;
                padding: 10px 24px;
                border-radius: 20px;
                border: none;
                font-weight: 900;
                font-size: 16px;
                box-shadow: 0 4px 8px rgba(143,0,255,0.6);
                transition: all 0.3s ease;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                            stop:0 #d400ff, stop:1 #7f00ff);
                box-shadow: 0 6px 14px rgba(255,0,255,0.8);
            }}
            QPushButton:pressed {{
                background: {self.secondary_color};
                box-shadow: none;
            }}
        """)
        self.refresh_btn.clicked.connect(self.refresh_all_data)

        btn_layout.addWidget(self.refresh_btn)
        btn_layout.addStretch()

        main_layout.addWidget(splitter)
        main_layout.addLayout(btn_layout)

        central_widget = QWidget()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        self.statusBar().showMessage("准备就绪")

    def load_user_data(self):
        try:
            results = self.db.get_all_users()
            self.user_table.setRowCount(0)
            self.user_table.setRowCount(len(results))
            for row, (user_id, username, reg_time) in enumerate(results):
                id_item = QTableWidgetItem(str(user_id))
                id_item.setTextAlignment(Qt.AlignCenter)
                self.user_table.setItem(row, 0, id_item)

                name_item = QTableWidgetItem(username)
                name_item.setTextAlignment(Qt.AlignCenter)
                self.user_table.setItem(row, 1, name_item)

                formatted_time = self.format_register_time(reg_time)
                time_item = QTableWidgetItem(formatted_time)
                time_item.setTextAlignment(Qt.AlignCenter)
                self.user_table.setItem(row, 2, time_item)

            self.statusBar().showMessage(f"共加载 {len(results)} 个账号")
        except Exception as e:
            QMessageBox.critical(self, "加载失败", f"无法加载用户数据: {str(e)}")

    def load_face_data(self, user_id):
        try:
            results = self.db.get_faces_by_user(user_id)
            self.face_table.setRowCount(0)
            self.face_table.setRowCount(len(results))
            for row, face in enumerate(results):
                face_id = face['id']
                name = face['name']
                reg_time = face['register_time']

                id_item = QTableWidgetItem(str(face_id))
                id_item.setTextAlignment(Qt.AlignCenter)
                self.face_table.setItem(row, 0, id_item)

                name_item = QTableWidgetItem(name)
                name_item.setTextAlignment(Qt.AlignCenter)
                self.face_table.setItem(row, 1, name_item)

                formatted_time = self.format_register_time(reg_time)
                time_item = QTableWidgetItem(formatted_time)
                time_item.setTextAlignment(Qt.AlignCenter)
                self.face_table.setItem(row, 2, time_item)

                delete_btn = QPushButton("删除")
                delete_btn.setMinimumHeight(30)
                delete_btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: #e100ff;
                        color: white;
                        padding: 4px 12px;
                        border-radius: 3px;
                        border: none;
                        font-weight: bold;
                    }}
                    QPushButton:hover {{
                        background-color: #b300cc;
                    }}
                """)
                delete_btn.clicked.connect(lambda checked, fid=face_id: self.delete_face(fid))
                self.face_table.setCellWidget(row, 3, delete_btn)

            self.face_table.setColumnWidth(3, 80)
            self.statusBar().showMessage(f"已加载用户ID {user_id} 的 {len(results)} 条人脸数据")

            username = self.db.get_username_by_id(user_id)
            self.face_label.setText(f"人脸数据 (账号: {username})")

        except Exception as e:
            QMessageBox.critical(self, "加载失败", f"无法加载人脸数据: {str(e)}")

    def on_user_selected(self, row, column):
        user_id_item = self.user_table.item(row, 0)
        if user_id_item:
            self.current_user_id = int(user_id_item.text())
            self.load_face_data(self.current_user_id)

    def delete_face(self, face_id):
        reply = QMessageBox.question(
            self, "确认删除",
            "确定要删除这条人脸数据吗？此操作不可恢复。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            success, msg = self.db.delete_face_by_id(face_id)
            if success:
                if self.current_user_id:
                    self.load_face_data(self.current_user_id)
                QMessageBox.information(self, "删除成功", msg)
            else:
                QMessageBox.critical(self, "删除失败", msg)

    def refresh_all_data(self):
        self.load_user_data()
        if self.current_user_id:
            self.load_face_data(self.current_user_id)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    font = QFont("SimHei")
    app.setFont(font)
    window = UserFaceManager()
    window.show()
    sys.exit(app.exec_())
