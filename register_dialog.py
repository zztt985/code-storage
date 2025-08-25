from PyQt5.QtGui import QImage, QPixmap, QFont
from PyQt5.QtWidgets import (QDialog, QLabel, QLineEdit, QPushButton,
                             QVBoxLayout, QHBoxLayout, QWidget)
from PyQt5.QtCore import QTimer, Qt
import cv2


class RegisterDialog(QDialog):
    PRIMARY_COLOR = "#8e44ad"
    SECONDARY_COLOR = "#9b59b6"
    ACCENT_COLOR = "#e91e63"
    LIGHT_COLOR = "#f8f0fc"
    DARK_COLOR = "#6c3483"
    SHADOW_COLOR = "rgba(233,30,99,0.3)"

    def __init__(self, face_manager):
        super().__init__()
        self.face_manager = face_manager
        self.setWindowTitle("人脸注册")
        self.setGeometry(500, 200, 800, 600)
        self.setFont(QFont("Microsoft YaHei", 10))

        self.setStyleSheet(f"""
            QDialog {{
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 {self.LIGHT_COLOR},
                    stop:1 white);
                border-radius: 15px;
            }}
            QLabel#titleLabel {{
                color: {self.PRIMARY_COLOR};
                font-size: 28px;
                font-weight: 900;
                letter-spacing: 1.5px;
                padding-bottom: 12px;
                text-shadow: 1.5px 1.5px 3px {self.SHADOW_COLOR};
            }}
            QLabel {{
                color: {self.DARK_COLOR};
                font-size: 16px;
            }}
            QPushButton {{
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 {self.ACCENT_COLOR},
                    stop:1 {self.SECONDARY_COLOR});
                color: white;
                border-radius: 22px;
                padding: 12px 28px;
                font-size: 16px;
                font-weight: 700;
                box-shadow: 0 6px 18px {self.SHADOW_COLOR};
                transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
            }}
            QPushButton:disabled {{
                background-color: #ccc;
                color: #888;
                box-shadow: none;
            }}
            QPushButton:hover:!disabled {{
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ff4081,
                    stop:1 #ab47bc);
                box-shadow: 0 10px 25px rgba(255, 64, 129, 0.7);
                transform: translateY(-3px);
            }}
            QPushButton:pressed:!disabled {{
                background-color: {self.ACCENT_COLOR};
                box-shadow: none;
                transform: translateY(0);
            }}
            QLineEdit {{
                padding: 14px 18px;
                border: 2px solid {self.SECONDARY_COLOR};
                border-radius: 14px;
                background-color: white;
                font-size: 16px;
                color: {self.DARK_COLOR};
                selection-background-color: {self.ACCENT_COLOR};
                transition: border-color 0.3s ease;
            }}
            QLineEdit:focus {{
                border-color: {self.ACCENT_COLOR};
                outline: none;
                box-shadow: 0 0 8px {self.ACCENT_COLOR};
            }}
            QWidget#videoContainer {{
                background: white;
                border-radius: 15px;
                border: 2px solid {self.SECONDARY_COLOR};
                box-shadow: 0 12px 36px rgba(155, 89, 182, 0.25);
                padding: 18px;
                transition: box-shadow 0.3s ease;
            }}
            QWidget#videoContainer:hover {{
                box-shadow: 0 16px 48px rgba(233, 30, 99, 0.3);
            }}
        """)

        self.setWindowFlags(self.windowFlags() | Qt.WindowMaximizeButtonHint)
        self.setMinimumSize(640, 480)
        self.aspect_ratio = 4 / 3
        self.scale_factor = 1.0
        self.min_scale = 0.5
        self.max_scale = 2.0

        self.init_ui()

        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.timer = self.startTimer(30)
        self.current_frame = None

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(22)

        title_label = QLabel("人脸注册")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        video_container = QWidget()
        video_container.setObjectName("videoContainer")
        video_layout = QVBoxLayout(video_container)
        video_layout.setContentsMargins(0, 0, 0, 0)
        self.video_label = QLabel()
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setMinimumSize(480, 360)
        video_layout.addWidget(self.video_label)
        main_layout.addWidget(video_container)

        scale_widget = QWidget()
        scale_layout = QHBoxLayout(scale_widget)
        scale_layout.setContentsMargins(0, 8, 0, 8)
        scale_layout.setSpacing(18)

        self.zoom_out_btn = QPushButton("缩小 (-)")
        self.zoom_out_btn.clicked.connect(self.zoom_out)
        self.zoom_out_btn.setMinimumHeight(44)
        self.zoom_out_btn.setEnabled(False)  # 初始缩小按钮禁用

        self.zoom_in_btn = QPushButton("放大 (+)")
        self.zoom_in_btn.clicked.connect(self.zoom_in)
        self.zoom_in_btn.setMinimumHeight(44)

        scale_layout.addWidget(self.zoom_out_btn)
        scale_layout.addWidget(self.zoom_in_btn)
        scale_layout.addStretch()
        main_layout.addWidget(scale_widget)

        control_widget = QWidget()
        control_layout = QHBoxLayout(control_widget)
        control_layout.setContentsMargins(0, 8, 0, 8)
        control_layout.setSpacing(28)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("请输入姓名")
        self.name_input.setMinimumWidth(240)
        self.name_input.setMinimumHeight(44)
        self.name_input.textChanged.connect(self.reset_name_input_style)

        self.capture_btn = QPushButton("拍照注册")
        self.capture_btn.clicked.connect(self.capture_face)
        self.capture_btn.setMinimumHeight(44)
        self.capture_btn.setMinimumWidth(150)

        control_layout.addWidget(self.name_input)
        control_layout.addWidget(self.capture_btn)
        control_layout.addStretch()

        main_layout.addWidget(control_widget)

        self.setLayout(main_layout)

    def reset_name_input_style(self):
        self.name_input.setStyleSheet(
            f"padding: 14px 18px; border: 2px solid {self.SECONDARY_COLOR}; border-radius: 14px; color: {self.DARK_COLOR};"
        )
        self.name_input.setPlaceholderText("请输入姓名")

    def zoom_in(self):
        if self.scale_factor < self.max_scale:
            self.scale_factor = round(self.scale_factor + 0.1, 2)
            self.update_video_display()
        self.update_zoom_buttons_state()

    def zoom_out(self):
        if self.scale_factor > self.min_scale:
            self.scale_factor = round(self.scale_factor - 0.1, 2)
            self.update_video_display()
        self.update_zoom_buttons_state()

    def update_zoom_buttons_state(self):
        self.zoom_in_btn.setEnabled(self.scale_factor < self.max_scale)
        self.zoom_out_btn.setEnabled(self.scale_factor > self.min_scale)

    def update_video_display(self):
        if self.current_frame is not None:
            rgb_img = cv2.cvtColor(self.current_frame, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_img.shape
            bytes_per_line = ch * w

            label_width = self.video_label.width()
            label_height = self.video_label.height()
            base_scale = min(label_width / w, label_height / h)
            display_w = int(w * base_scale * self.scale_factor)
            display_h = int(h * base_scale * self.scale_factor)

            q_img = QImage(rgb_img.data, w, h, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(q_img).scaled(
                display_w, display_h,
                Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            self.video_label.setPixmap(pixmap)

    def timerEvent(self, event):
        ret, frame = self.cap.read()
        if ret:
            self.current_frame = frame
            self.update_video_display()

    def capture_face(self):
        name = self.name_input.text().strip()
        if not name:
            self.name_input.setStyleSheet(
                f"border: 2px solid {self.ACCENT_COLOR}; padding: 14px 18px; border-radius: 14px;"
            )
            self.name_input.setPlaceholderText("请输入姓名")
            return

        if self.current_frame is not None:
            _, buffer = cv2.imencode(".jpg", self.current_frame)
            success, msg = self.face_manager.register_face(name, buffer.tobytes())
            if success:
                self.accept()
            else:
                self.name_input.setStyleSheet(
                    f"border: 2px solid {self.ACCENT_COLOR}; padding: 14px 18px; border-radius: 14px;"
                )
                self.name_input.setPlaceholderText(msg)

    def resizeEvent(self, event):
        self.update_video_display()
        super().resizeEvent(event)

    def closeEvent(self, event):
        self.cap.release()
        super().closeEvent(event)
