from PyQt5.QtWidgets import QWidget, QLabel, QMessageBox, QPushButton, QVBoxLayout, QHBoxLayout
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import QTimer, Qt, QThread, pyqtSignal
import cv2
import numpy as np


class FrameProcessor(QThread):
    frame_processed = pyqtSignal(np.ndarray, str)

    def __init__(self, face_manager):
        super().__init__()
        self.face_manager = face_manager
        self.running = True
        self.frame = None
        self.lock = False

    def set_frame(self, frame):
        if not self.lock:
            self.frame = frame.copy()

    def run(self):
        while self.running:
            if self.frame is not None and not self.lock:
                self.lock = True
                try:
                    results = self.face_manager.recognize_face(self.frame)
                    recognized_name = "未识别"
                    for name, (top, right, bottom, left) in results:
                        top = max(0, min(top, self.frame.shape[0]))
                        bottom = max(0, min(bottom, self.frame.shape[0]))
                        left = max(0, min(left, self.frame.shape[1]))
                        right = max(0, min(right, self.frame.shape[1]))

                        cv2.rectangle(self.frame, (left, top), (right, bottom), (142, 68, 173), 3)  # 紫色边框

                        text_y = min(bottom + 25, self.frame.shape[0] - 10)
                        text_x = left

                        # 白底紫色字体，黑色边框文字
                        cv2.putText(self.frame, name, (text_x, text_y),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4)
                        cv2.putText(self.frame, name, (text_x, text_y),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (142, 68, 173), 2)

                        if name != "Unknown":
                            recognized_name = name
                    self.frame_processed.emit(self.frame, recognized_name)
                except Exception as e:
                    print(f"处理帧错误: {e}")
                finally:
                    self.lock = False
                    self.frame = None
            self.msleep(10)

    def stop(self):
        self.running = False
        self.wait()


class RecognitionWindow(QWidget):
    # 统一鲜艳紫粉主题色
    PRIMARY_COLOR = "#8e44ad"      # 深紫
    SECONDARY_COLOR = "#9b59b6"    # 淡紫
    ACCENT_COLOR = "#e91e63"       # 鲜艳粉红
    LIGHT_COLOR = "#f8f0fc"        # 淡紫白
    DARK_COLOR = "#6c3483"         # 更深紫
    SHADOW_COLOR = "rgba(233,30,99,0.25)"  # 粉色阴影

    def __init__(self, face_manager):
        super().__init__()
        self.face_manager = face_manager
        self.setWindowTitle("实时人脸识别")
        self.setGeometry(800, 300, 800, 600)
        self.aspect_ratio = 4 / 3

        self.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 {self.LIGHT_COLOR}, stop:1 white);
                font-family: 'Microsoft YaHei', sans-serif;
            }}
            QLabel#titleLabel {{
                color: {self.PRIMARY_COLOR};
                font-size: 26px;
                font-weight: 900;
                letter-spacing: 1.3px;
                text-shadow: 1px 1px 2px {self.SHADOW_COLOR};
            }}
            QLabel#resultLabel {{
                font-size: 20px;
                font-weight: 700;
                padding: 15px;
                border-radius: 12px;
                border: 2px solid {self.SECONDARY_COLOR};
                background-color: white;
                color: {self.ACCENT_COLOR};
                text-align: center;
                box-shadow: 0 5px 15px {self.SHADOW_COLOR};
            }}
            QPushButton {{
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 {self.ACCENT_COLOR},
                    stop:1 {self.SECONDARY_COLOR});
                color: white;
                border-radius: 20px;
                padding: 12px 30px;
                font-size: 16px;
                font-weight: 700;
                box-shadow: 0 6px 20px {self.SHADOW_COLOR};
                transition: all 0.3s ease;
                min-width: 140px;
                min-height: 40px;
            }}
            QPushButton:hover {{
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ff4081,
                    stop:1 #ab47bc);
                box-shadow: 0 9px 25px rgba(255, 64, 129, 0.6);
            }}
            QPushButton:pressed {{
                background-color: {self.ACCENT_COLOR};
                box-shadow: none;
            }}
            QWidget#videoContainer {{
                background: white;
                border-radius: 20px;
                border: 2px solid {self.SECONDARY_COLOR};
                box-shadow: 0 15px 40px rgba(155, 89, 182, 0.25);
                padding: 15px;
            }}
        """)

        self.init_ui()

        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        self.processor = FrameProcessor(face_manager)
        self.processor.frame_processed.connect(self.update_ui)
        self.processor.start()

        self.timer = QTimer()
        self.timer.timeout.connect(self.capture_frame)
        self.timer.start(30)

    def init_ui(self):
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(30, 30, 30, 30)
        self.layout.setSpacing(20)

        title_label = QLabel("实时人脸识别")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(title_label)

        video_container = QWidget()
        video_container.setObjectName("videoContainer")
        video_layout = QVBoxLayout(video_container)
        video_layout.setContentsMargins(0, 0, 0, 0)

        self.video_label = QLabel()
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setMinimumSize(640, 480)
        video_layout.addWidget(self.video_label)

        self.layout.addWidget(video_container)

        self.result_label = QLabel("当前识别：等待中...")
        self.result_label.setObjectName("resultLabel")
        self.result_label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.result_label)

        btn_container = QWidget()
        btn_layout = QHBoxLayout(btn_container)
        btn_layout.setContentsMargins(0, 0, 0, 0)
        btn_layout.addStretch()

        self.exit_btn = QPushButton("退出识别")
        self.exit_btn.clicked.connect(self.close)

        btn_layout.addWidget(self.exit_btn)
        self.layout.addWidget(btn_container)

        self.setLayout(self.layout)

    def capture_frame(self):
        try:
            ret, frame = self.cap.read()
            if ret:
                self.processor.set_frame(frame)
        except Exception as e:
            QMessageBox.critical(self, "捕获错误", f"获取帧失败: {str(e)}")

    def update_ui(self, frame, recognized_name):
        try:
            rgb_img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_img.shape

            label_width = self.video_label.width()
            label_height = self.video_label.height()
            label_ratio = label_width / label_height

            if label_ratio > self.aspect_ratio:
                display_height = label_height
                display_width = int(display_height * self.aspect_ratio)
            else:
                display_width = label_width
                display_height = int(display_width / self.aspect_ratio)

            q_img = QImage(rgb_img.data, w, h, ch * w, QImage.Format_RGB888)
            scaled_pixmap = QPixmap.fromImage(q_img).scaled(
                display_width, display_height,
                Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            self.video_label.setPixmap(scaled_pixmap)

            self.result_label.setText(f"当前识别：{recognized_name}")

            # 识别状态颜色切换
            if recognized_name == "未识别":
                self.result_label.setStyleSheet(f"""
                    font-size: 20px;
                    font-weight: 700;
                    padding: 15px;
                    border-radius: 12px;
                    border: 2px solid {self.SECONDARY_COLOR};
                    background-color: white;
                    color: {self.ACCENT_COLOR};
                    box-shadow: 0 5px 15px {self.SHADOW_COLOR};
                """)
            else:
                self.result_label.setStyleSheet(f"""
                    font-size: 20px;
                    font-weight: 700;
                    padding: 15px;
                    border-radius: 12px;
                    border: 2px solid #27ae60;
                    background-color: white;
                    color: #27ae60;
                    box-shadow: 0 5px 15px rgba(39, 174, 96, 0.3);
                """)
        except Exception as e:
            print(f"UI更新错误: {e}")

    def resizeEvent(self, event):
        # 重新调整视频显示
        if hasattr(self, 'video_label') and self.video_label.pixmap():
            self.update_ui(cv2.cvtColor(np.array(self.video_label.pixmap().toImage()), cv2.COLOR_RGB2BGR),
                           self.result_label.text().split("：")[-1])
        super().resizeEvent(event)

    def closeEvent(self, event):
        self.timer.stop()
        self.processor.stop()
        if self.cap.isOpened():
            self.cap.release()
        super().closeEvent(event)
