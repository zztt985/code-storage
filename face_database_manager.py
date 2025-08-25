import sys
import sqlite3
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QTableWidget, QTableWidgetItem,
                             QPushButton, QVBoxLayout, QWidget, QMessageBox, QHBoxLayout,
                             QHeaderView)
from PyQt5.QtCore import Qt, QDateTime, QDate, QTime
from PyQt5.QtGui import QFont, QIcon, QColor, QPalette


class FaceDatabaseManager(QMainWindow):
    def __init__(self):
        super().__init__()
        # 设置中文字体
        font = QFont("SimHei", 10)
        self.setFont(font)

        self.setWindowTitle("人脸数据管理系统")
        self.setGeometry(300, 150, 900, 650)
        self.setMinimumSize(800, 600)

        # 设置主题颜色
        self.primary_color = "#2c3e50"
        self.secondary_color = "#3498db"
        self.accent_color = "#e74c3c"
        self.background_color = "#f5f7fa"
        self.table_header_color = "#34495e"
        self.table_alternate_color = "#ecf0f1"

        self.init_ui()
        self.load_face_data()

    def init_ui(self):
        # 设置窗口样式
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {self.background_color};
            }}
        """)

        # 创建主布局并添加边距
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        # 创建表格
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["姓名", "录入时间", "操作"])

        # 表格样式设置
        self.table.setStyleSheet(f"""
            QTableWidget {{
                background-color: white;
                alternate-background-color: {self.table_alternate_color};
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                gridline-color: #bdc3c7;
            }}
            QHeaderView::section {{
                background-color: {self.table_header_color};
                color: white;
                padding: 8px;
                border: 1px solid #2c3e50;
                font-weight: bold;
            }}
        """)

        # 表头设置
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.Fixed)
        self.table.verticalHeader().setVisible(False)  # 隐藏行号
        self.table.setAlternatingRowColors(True)  # 交替行颜色
        self.table.setSelectionBehavior(QTableWidget.SelectRows)  # 整行选择
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)  # 禁止编辑

        # 添加按钮区域
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.refresh_btn = QPushButton("刷新列表")
        self.refresh_btn.setIcon(QIcon.fromTheme("view-refresh", QIcon()))  # 尝试加载系统刷新图标
        self.refresh_btn.setMinimumHeight(36)
        self.refresh_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.secondary_color};
                color: white;
                padding: 8px 16px;
                border-radius: 4px;
                border: none;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #2980b9;
            }}
            QPushButton:pressed {{
                background-color: #2471a3;
            }}
        """)
        self.refresh_btn.clicked.connect(self.load_face_data)

        btn_layout.addWidget(self.refresh_btn)
        btn_layout.addStretch()

        # 添加到主布局
        main_layout.addWidget(self.table)
        main_layout.addLayout(btn_layout)

        # 设置中心部件
        central_widget = QWidget()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

    def load_face_data(self):
        """从数据库加载人脸数据并显示在表格中"""
        # 清空表格
        self.table.setRowCount(0)

        try:
            conn = sqlite3.connect("face_db.sqlite")
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, register_time FROM faces ORDER BY register_time DESC")
            results = cursor.fetchall()
            conn.close()

            # 填充表格
            self.table.setRowCount(len(results))
            for row, (face_id, name, reg_time) in enumerate(results):
                # 格式化时间显示
                try:
                    # 尝试解析时间字符串为datetime对象
                    if isinstance(reg_time, str):
                        # 处理不同格式的时间字符串
                        if len(reg_time) == 19:  # 假设格式为 "YYYY-MM-DD HH:MM:SS"
                            dt = datetime.strptime(reg_time, "%Y-%m-%d %H:%M:%S")
                        else:
                            dt = datetime.fromisoformat(reg_time)
                    else:  # 如果是其他类型（如timestamp）
                        dt = datetime.fromtimestamp(reg_time)
                    formatted_time = dt.strftime("%Y-%m-%d %H:%M:%S")
                except:
                    formatted_time = str(reg_time)  # 无法解析时使用原始值

                # 姓名单元格
                name_item = QTableWidgetItem(name)
                name_item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row, 0, name_item)

                # 时间单元格
                time_item = QTableWidgetItem(formatted_time)
                time_item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row, 1, time_item)

                # 删除按钮
                delete_btn = QPushButton("删除")
                delete_btn.setMinimumHeight(30)
                delete_btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {self.accent_color};
                        color: white;
                        padding: 4px 12px;
                        border-radius: 3px;
                        border: none;
                    }}
                    QPushButton:hover {{
                        background-color: #c0392b;
                    }}
                    QPushButton:pressed {{
                        background-color: #a52a1d;
                    }}
                """)
                delete_btn.clicked.connect(lambda checked, id=face_id: self.delete_face(id))
                self.table.setCellWidget(row, 2, delete_btn)

            # 固定删除按钮列宽
            self.table.setColumnWidth(2, 100)

            # 状态栏显示信息
            self.statusBar().showMessage(f"共加载 {len(results)} 条记录")

        except Exception as e:
            QMessageBox.critical(self, "加载失败", f"无法加载人脸数据: {str(e)}")

    def delete_face(self, face_id):
        """删除指定ID的人脸数据"""
        reply = QMessageBox.question(
            self, "确认删除",
            "确定要删除这条人脸数据吗？此操作不可恢复。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            try:
                conn = sqlite3.connect("face_db.sqlite")
                cursor = conn.cursor()
                cursor.execute("DELETE FROM faces WHERE id = ?", (face_id,))
                conn.commit()
                conn.close()

                # 重新加载数据
                self.load_face_data()
                QMessageBox.information(self, "删除成功", "人脸数据已成功删除")

            except Exception as e:
                QMessageBox.critical(self, "删除失败", f"删除人脸数据时出错: {str(e)}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    # 确保中文显示正常
    font = QFont("SimHei")
    app.setFont(font)
    window = FaceDatabaseManager()
    window.show()
    sys.exit(app.exec_())