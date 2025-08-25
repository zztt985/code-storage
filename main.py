import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QLabel, QVBoxLayout, QWidget, QDialog
from PyQt5.QtCore import Qt
from face_manager import FaceManager
from database import init_db
from auth_dialogs import LoginDialog


class MainWindow(QMainWindow):
    # 统一主题色
    PRIMARY_COLOR = "#8e44ad"      # 深紫
    SECONDARY_COLOR = "#9b59b6"    # 淡紫
    ACCENT_COLOR = "#e91e63"       # 鲜艳粉红
    LIGHT_COLOR = "#f8f0fc"        # 淡紫白
    DARK_COLOR = "#6c3483"         # 更深紫
    SHADOW_COLOR = "rgba(233,30,99,0.25)"  # 粉色阴影

    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.setWindowTitle("人脸识别系统 v1.0")
        self.setGeometry(300, 300, 800, 600)

        init_db()
        self.face_manager = FaceManager(user_id=user_id)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(40)
        layout.setContentsMargins(60, 60, 60, 60)

        self.title_label = QLabel("人脸识别系统", self)
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setStyleSheet(f"""
            font-size: 36px; 
            font-weight: 900; 
            color: {self.PRIMARY_COLOR};
            letter-spacing: 1.5px;
            text-shadow: 2px 2px 8px {self.SHADOW_COLOR};
            margin-bottom: 40px;
        """)

        self.btn_register = QPushButton("人脸注册", self)
        self.btn_register.setMinimumSize(240, 70)
        self.btn_register.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 {self.ACCENT_COLOR}, stop:1 {self.SECONDARY_COLOR});
                color: white;
                font-size: 22px;
                font-weight: 700;
                border-radius: 25px;
                border: none;
                box-shadow: 0 6px 20px {self.SHADOW_COLOR};
                transition: all 0.3s ease;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #ff4081, stop:1 #ab47bc);
                box-shadow: 0 9px 30px rgba(255, 64, 129, 0.6);
            }}
            QPushButton:pressed {{
                background-color: {self.ACCENT_COLOR};
                box-shadow: none;
            }}
        """)
        self.btn_register.clicked.connect(self.open_register)

        self.btn_recognize = QPushButton("实时识别", self)
        self.btn_recognize.setMinimumSize(240, 70)
        self.btn_recognize.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 {self.SECONDARY_COLOR}, stop:1 {self.DARK_COLOR});
                color: white;
                font-size: 22px;
                font-weight: 700;
                border-radius: 25px;
                border: none;
                box-shadow: 0 6px 20px {self.SHADOW_COLOR};
                transition: all 0.3s ease;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #a87ad6, stop:1 #764ba2);
                box-shadow: 0 9px 30px rgba(155, 89, 182, 0.6);
            }}
            QPushButton:pressed {{
                background-color: {self.SECONDARY_COLOR};
                box-shadow: none;
            }}
        """)
        self.btn_recognize.clicked.connect(self.open_recognition)

        from database import get_username_by_id
        username = get_username_by_id(user_id)
        self.status_label = QLabel(f"当前登录: {username}", self)
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet(f"""
            font-size: 18px; 
            color: {self.DARK_COLOR};
            margin-top: 30px;
            font-weight: 600;
            letter-spacing: 0.7px;
        """)

        layout.addWidget(self.title_label)
        layout.addWidget(self.btn_register, alignment=Qt.AlignCenter)
        layout.addWidget(self.btn_recognize, alignment=Qt.AlignCenter)
        layout.addWidget(self.status_label)

        self.setStyleSheet(f"background-color: {self.LIGHT_COLOR};")

    def open_register(self):
        from register_dialog import RegisterDialog
        dialog = RegisterDialog(self.face_manager)
        dialog.exec_()
        self.status_label.setText(f"注册完成！数据库已更新")

    def open_recognition(self):
        from recognition_window import RecognitionWindow
        self.recognition_win = RecognitionWindow(self.face_manager)
        self.recognition_win.show()
        self.status_label.setText("进入实时识别模式...")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    login_dialog = LoginDialog()
    if login_dialog.exec_() != QDialog.Accepted:
        sys.exit(0)

    window = MainWindow(login_dialog.user_id)
    window.show()
    sys.exit(app.exec_())
